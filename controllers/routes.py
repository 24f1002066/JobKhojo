import os
from main import app 
from flask import flash, render_template, session,redirect,url_for,request,send_from_directory,abort
from werkzeug.utils import secure_filename
from controller.access import role_required
from controller.models import *


def save_resume(resume, user_id):
    # only pdf, and the user id in the name so two students can not overwrite each other
    filename=secure_filename(resume.filename)
    if not filename.lower().endswith('.pdf'):
        return None
    filename=f'{user_id}_{filename}'
    folder=os.path.join(app.config['UPLOAD_FOLDER'],'student_resume')
    os.makedirs(folder,exist_ok=True)
    resume.save(os.path.join(folder,filename))
    return 'student_resume/'+filename

def delete_account(user_id):
    user=db.session.get(User,user_id)
    if not user or user.user_role=='Admin':
        flash('Invalid user ID')
        return redirect(url_for('home'))
    db.session.delete(user)
    db.session.commit()
    flash('Account deleted')
    return redirect(url_for('home'))

@app.route('/')
def home():
    if 'Company' in session.get('user_role', [None]):
        blacklisted_ids=db.session.query(Blacklist.user_id)
      
        users=User.query.filter(~User.user_id.in_(blacklisted_ids))
        students=StudentProfile.query.filter(~StudentProfile.user_id.in_(blacklisted_ids))
        companies=CompanyProfile.query.filter(~CompanyProfile.user_id.in_(blacklisted_ids))
        
        return render_template('home.html',students=students
                               ,companies=companies,users=users)
    
    elif 'Student' in session.get('user_role', [None]):
        blacklisted_ids=db.session.query(Blacklist.user_id)
        companies=CompanyProfile.query.filter(~CompanyProfile.user_id.in_(blacklisted_ids))
        students=StudentProfile.query.filter(~StudentProfile.user_id.in_(blacklisted_ids))
        student_profile=StudentProfile.query.filter_by(user_id=session['user_id']).first()
        if student_profile:
            current_student_id=student_profile.student_id
            applied=db.session.query(Application.placement_drive_id).filter_by(student_id=current_student_id)
            drives=PlacementDrive.query.filter(~PlacementDrive.placement_drive_id.in_(applied))
        else:
            current_student_id=None
            applied=[]
            drives=PlacementDrive.query.all()
        return render_template('home.html',students=students,companies=companies,drives=drives)
    
    else:
        Students=StudentProfile.query.all()
        Company=CompanyProfile.query.all()
        Users=User.query.all()
        blacklisted_ids=db.session.query(Blacklist.user_id)
        users=User.query.filter(~User.user_id.in_(blacklisted_ids))
        students=StudentProfile.query.filter(~StudentProfile.user_id.in_(blacklisted_ids))
        companies=CompanyProfile.query.filter(~CompanyProfile.user_id.in_(blacklisted_ids))
        drives=PlacementDrive.query.all()
        return render_template('home.html',students=students,Users=Users,Students=Students,Company=Company
                               ,companies=companies,users=users,drives=drives)








@app.route('/studentprofile' , methods=['GET', 'POST'])
@role_required('Student')
def student_profile():
    if 'user_email' in session:
        userid=session['user_id']
        existing_student = StudentProfile.query.filter_by(user_id=userid).first()
        if existing_student:
            flash('You have already created a profile, you can edit it if you want')
            return redirect(url_for('home'))
            
        else:
            if request.method == 'GET':
                return render_template('studentprofile.html')
            
            if request.method == 'POST':
                user_id= User.query.filter_by(user_id=session['user_id']).first().user_id
                student_first_name = request.form.get('student_first_name', None)
                student_middle_name = request.form.get('student_middle_name', None)
                student_last_name = request.form.get('student_last_name', None)
                student_mail = User.query.filter_by(user_mail=session['user_email']).first().user_mail
                student_contact = request.form.get('student_contact', None)
                student_university = request.form.get('student_university', None)
                student_college = request.form.get('student_college', None)
                student_qualification = request.form.get('student_qualification', None)
                graduation_year = request.form.get('graduation_year', None)
                student_course = request.form.get('student_course', None)
                student_year_of_study = request.form.get('student_year_of_study', None)
                resume = request.files.get('resume_file', None) 
                role_id = Role.query.filter_by(name='Student').first().role_id
                #data validation
                if not student_first_name:
                    flash('First name is required')
                    return render_template('studentprofile.html')
                
                if not student_last_name:
                    flash('Last name is required') 
                    return render_template('studentprofile.html')
                
                if not student_mail:
                    flash('Email is required')
                    return render_template('studentprofile.html')
                
                if not student_contact:
                    flash('Contact number is required')
                    return render_template('studentprofile.html')   
                
                if not student_university:
                    flash('University is required')
                    return render_template('studentprofile.html')   
                if not student_college:
                    flash('College is required')
                    return render_template('studentprofile.html')
                
                if not student_qualification:
                    flash('Qualification is required')
                    return render_template('studentprofile.html')
                
                if not graduation_year:
                    flash('Graduation year is required')
                    return render_template('studentprofile.html')
                if not student_course:
                    flash('Course is required')
                    return render_template('studentprofile.html')
                
                if not student_year_of_study:
                    flash('Year of study is required')
                    return render_template('studentprofile.html')
                
                if not student_mail or '@' not in student_mail:
                    flash('Invalid email format')
                    return render_template('studentprofile.html')
                
                if student_contact == None:
                    flash('Contact number is required')
                    return render_template('studentprofile.html')
                existing_contact= StudentProfile.query.filter_by(student_contact=student_contact).first()
                if existing_contact:
                    flash('This contact number is already associated with another profile')
                    return render_template('studentprofile.html')
                if len(student_contact) != 10 or not student_contact.isdigit():
                    flash('Invalid contact number. Contact number should be 10 digits long and contain only numbers.')
                    return render_template('studentprofile.html')
                
                if student_mail== None:
                    flash('Email is required')
                    return render_template('studentprofile.html')
                
                
                resume_url = None
                
                if resume :
                    resume_url=save_resume(resume,user_id)
                    if not resume_url:
                        flash('Resume should be a PDF file')
                        return render_template('studentprofile.html')



                student_profile = StudentProfile(user_id=user_id, student_first_name=student_first_name, 
                                                student_middle_name=student_middle_name, student_last_name=student_last_name, 
                                                student_mail=student_mail, student_contact=student_contact, 
                                                student_university=student_university, student_college=student_college, 
                                                student_qualification=student_qualification, graduation_year=graduation_year, 
                                                student_course=student_course, student_year_of_study=student_year_of_study,
                                                resume_url=resume_url,role_id=role_id)
                db.session.add(student_profile)
                db.session.commit()
                flash('Profile Added successfully')
                return redirect(url_for('home'))
                        
    else:
        flash('login to create your profile')
        return redirect(url_for('login'))


# @app.route('/application',methods=['GET','POST'])
# def application():
#     if 'Student' in session.get('user_role',[None]):



@app.route('/companyprofile' , methods=['GET', 'POST'])
@role_required('Company')
def company_profile():
    if 'Company' in session.get('user_role', [None]):
        userid=session['user_id']
        existing_company = CompanyProfile.query.filter_by(user_id=userid).first()
        if existing_company:
            flash('You have already created a profile, you can edit it if you want')
            return redirect(url_for('home'))
        else:

            if request.method == 'GET':
                return render_template('companyprofile.html')
            
            if request.method == 'POST':
                user_id= User.query.filter_by(user_mail=session['user_email']).first().user_id
                company_name = request.form.get('company_name', None)
                company_mail = User.query.filter_by(user_mail=session['user_email']).first().user_mail
                company_description = request.form.get('company_description', None)
                company_HR_contact = request.form.get('company_HR_contact', None)
                company_website = request.form.get('company_website', None)
                role_id = Role.query.filter_by(name='Company').first().role_id

                #data validation
                if not company_name:
                    flash('Company name is required')
                    return render_template('companyprofile.html')

                if not company_mail or '@' not in company_mail:
                    flash('Invalid email format')
                    return render_template('companyprofile.html')
                
                if not company_HR_contact:
                    flash('HR contact number is required')
                    return render_template('companyprofile.html')
                
                if not company_website:
                    flash('Company website is required')
                    return render_template('companyprofile.html')
                
            

                
                company_profile = CompanyProfile(user_id=user_id, company_name=company_name, company_mail=company_mail, company_description=company_description, company_HR_contact=company_HR_contact, company_website=company_website, role_id=role_id)
                db.session.add(company_profile)
                db.session.commit()
                flash('Profile created successfully')
                return redirect(url_for('home'))
                
    else:  
        flash('You are not authorized to access this page')
        return redirect(url_for('home'))


@app.route('/placementdrive' , methods=['GET', 'POST'])
@role_required('Company')
def placement_drive():
    company=CompanyProfile.query.filter_by(user_id=session['user_id']).first()
    if not company:
        flash('Complete your company profile to create placement drives')
        return redirect(url_for('company_profile'))

    if request.method == 'GET':
        return render_template('placementdrive.html')

    if request.method == 'POST':
        job_title = request.form.get('job_title', None)
        drive_description = request.form.get('drive_description', None)
        job_location = request.form.get('job_location', None)
        job_mode = request.form.get('job_mode', None)
        elegibility_criteria = request.form.get('elegibility_criteria', None)
        drive_date = request.form.get('drive_date', None)
        status = request.form.get('status', None)

        #data validation
        if not job_title or not job_location or not job_mode or not elegibility_criteria or not drive_date or not status:
            flash('Fill in every field except the description')
            return render_template('placementdrive.html')

        placement_drive = PlacementDrive(company_id=company.company_id, company_name=company.company_name, job_title=job_title,
                                         drive_description=drive_description, job_location=job_location, job_mode=job_mode,
                                         elegibility_criteria=elegibility_criteria, drive_date=drive_date, status=status)
        db.session.add(placement_drive)
        db.session.commit()
        flash('Drive sent to the admin for approval')
        return redirect(url_for('home'))

@app.route('/approve_users',methods=['GET'])
@role_required('Admin')
def approve_users():
    return render_template('approve_users.html',clients=User.query.all())

#approve

@app.route('/approve_drives')
@role_required('Admin')
def approve_drives():
    drives=PlacementDrive.query.all()
    
    return render_template('approve_drives.html',drives=drives)


# i have to fix
@app.route('/view_students/<int:user_id>')
@role_required('Admin')
def view_students(user_id):
    blacklisted_ids=db.session.query(Blacklist.user_id)
    students=StudentProfile.query.filter(StudentProfile.user_id==user_id,~StudentProfile.user_id.in_(blacklisted_ids))
    return render_template('viewstudent.html',
                           students=students)


#view

@app.route('/view_company/<int:user_id>')
@role_required('Admin')
def view_company(user_id):
    blacklisted_ids=db.session.query(Blacklist.user_id)
    companies=CompanyProfile.query.filter(CompanyProfile.user_id==user_id,~CompanyProfile.user_id.in_(blacklisted_ids))
    return render_template('viewcompany.html',companies=companies)


# ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^


#apply
@app.route('/apply_job/<int:placement_drive_id>', methods=['POST'])
@role_required('Student')
def apply_job(placement_drive_id):
    student=StudentProfile.query.filter_by(user_id=session['user_id']).first()
    if not student:
        flash('Add your profile before you apply')
        return redirect(url_for('home'))
    drive=db.session.get(PlacementDrive,placement_drive_id)
    if not drive or not drive.is_approved or drive.status!='open':
        flash('This drive is not open for applications')
        return redirect(url_for('home'))
    existing=Application.query.filter_by(student_id=student.student_id,placement_drive_id=placement_drive_id ).first()
    if existing:
        flash('You have already applied')
        return redirect(url_for('home'))
    new_application=Application(student_id=student.student_id,placement_drive_id=placement_drive_id)
    db.session.add(new_application)
    db.session.commit()
    flash('Applied successfully')
    return redirect(url_for('home'))
#delete
@app.route('/delete_applied_drive/<int:application_id>', methods=['POST'])
@role_required('Student')
def delete_applied_drive(application_id):
    application = Application.query.filter_by(application_id=application_id).first()
    if not application or application.student.user_id != session['user_id']:
        flash('Application not found')
        return redirect(url_for('home'))
    db.session.delete(application)
    db.session.commit()
    flash('Application withdrawn')
    return redirect(url_for('home'))
    

@app.route('/delete_student/<int:user_id>', methods=['POST'])
@role_required('Admin')
def delete_student(user_id):
    student = StudentProfile.query.filter_by(user_id=user_id).first()
    if not student:
        flash('Invalid student ID')
        return redirect(url_for('home'))
    db.session.delete(student)
    db.session.commit() 
    flash('Student profile deleted successfully')
    return redirect(url_for('home'))



@app.route('/viewdrive')
@role_required('Admin')
def viewdrive():
    applications=Application.query.all()
    return render_template ('application_admin.html',applications=applications)

@app.route('/delete_company/<int:user_id>', methods=['POST'])
@role_required('Admin')
def delete_company(user_id):
    company = CompanyProfile.query.filter_by(user_id=user_id).first()
    if not company:
        flash('Invalid company ID')
        return redirect(url_for('home'))
    db.session.delete(company)
    db.session.commit()
    flash('Company profile deleted successfully')
    return redirect(url_for('home'))

@app.route('/delete_cuser/<int:user_id>', methods=['POST'])
@role_required('Admin')
def delete_cuser(user_id):
    return delete_account(user_id)

@app.route('/delete_suser/<int:user_id>', methods=['POST'])
@role_required('Admin')
def delete_suser(user_id):
    return delete_account(user_id)

@app.route('/approve_drive/<int:placement_drive_id>', methods=['POST'])
@role_required('Admin')
def approve_drive(placement_drive_id):
    drive = db.session.get(PlacementDrive, placement_drive_id)
    if drive:
        drive.is_approved = True
        db.session.commit()
        flash('Drive approved successfully.')
    else:
        flash('Drive not found.')
    return redirect(url_for('home'))

@app.route('/delete_placement_drive/<int:placement_drive_id>', methods=['POST'])
@role_required('Admin', 'Company')
def delete_placement_drive(placement_drive_id):
    placement_drive = PlacementDrive.query.filter_by(placement_drive_id=placement_drive_id).first()
    if not placement_drive:
        flash('Invalid placement drive ID')
        return redirect(url_for('home'))
    if 'Admin' not in session['user_role'] and placement_drive.company.user_id != session['user_id']:
        flash('You can delete only your own drives')
        return redirect(url_for('home'))
    db.session.delete(placement_drive)
    db.session.commit()
    flash('Placement drive deleted successfully')
    return redirect(url_for('home'))

@app.route('/update_placement_drive/<int:placement_drive_id>', methods=['GET', 'POST'])
@role_required('Company')
def update_placement_drive(placement_drive_id):
    placement_drive = db.session.get(PlacementDrive, placement_drive_id)
    if not placement_drive or placement_drive.company.user_id != session['user_id']:
        flash('Invalid placement drive ID')
        return redirect(url_for('home'))
    
    if request.method == 'GET':
        return render_template('update_placement_drive.html', placement_drive=placement_drive)
    
    if request.method == 'POST':
        job_title = request.form.get('job_title', None)
        drive_description = request.form.get('drive_description', None)
        job_location = request.form.get('job_location', None)
        job_mode = request.form.get('job_mode', None)
        elegibility_criteria = request.form.get('elegibility_criteria', None)
        drive_date = request.form.get('drive_date', None)
        status = request.form.get('status', None)

        #data validation
        if not job_title or not job_location or not job_mode or not elegibility_criteria or not drive_date or not status:
            flash('Fill in every field except the description')
            return render_template('update_placement_drive.html', placement_drive=placement_drive)

        
        placement_drive.job_title = job_title
        placement_drive.drive_description = drive_description
        placement_drive.job_location = job_location
        placement_drive.job_mode = job_mode
        placement_drive.elegibility_criteria = elegibility_criteria
        placement_drive.drive_date = drive_date
        placement_drive.status = status

        db.session.commit()
        flash('Placement drive updated successfully')
        return redirect(url_for('home'))
    
@app.route('/update_student_profile/<int:student_id>', methods=['GET', 'POST'])
@role_required('Student')
def update_student_profile(student_id):
    student_profile = db.session.get(StudentProfile, student_id)
    if not student_profile or student_profile.user_id != session['user_id']:
        flash('Invalid student ID')
        return redirect(url_for('home'))
    
    if request.method == 'GET':
        return render_template('update_studentprofile.html', student_profile=student_profile)
    
    if request.method == 'POST':
            student_first_name = request.form.get('student_first_name', None)
            student_middle_name = request.form.get('student_middle_name', None)
            student_last_name = request.form.get('student_last_name', None)
            student_mail = request.form.get('student_mail', None)
            student_contact = request.form.get('student_contact', None)
            student_university = request.form.get('student_university', None)
            student_college = request.form.get('student_college', None)
            student_qualification = request.form.get('student_qualification', None)
            graduation_year = request.form.get('graduation_year', None)
            student_course = request.form.get('student_course', None)
            student_year_of_study = request.form.get('student_year_of_study', None)
            resume = request.files.get('resume_file', None) 

            #data validation
            if not all([student_first_name, student_last_name, student_mail, student_contact, student_university,
                        student_college, student_qualification, graduation_year, student_course, student_year_of_study]):
                flash('Fill in every field except the middle name')
                return render_template('update_studentprofile.html', student_profile=student_profile)
            existing_mail = StudentProfile.query.filter_by(student_mail=student_mail).first()
            if existing_mail and existing_mail.student_id != student_id:
                flash('This email is already associated with another profile')
                return render_template('update_studentprofile.html', student_profile=student_profile)


            existing_contact= StudentProfile.query.filter_by(student_contact=student_contact).first()
            if existing_contact and existing_contact.student_id != student_id:
                flash('This contact number is already associated with another profile')
                return render_template('update_studentprofile.html', student_profile=student_profile)
            if len(student_contact) != 10 or not student_contact.isdigit():
                flash('Invalid contact number. Contact number should be 10 digits long and contain only numbers.')
                return render_template('update_studentprofile.html', student_profile=student_profile)
            
            # keep the old resume when no new file is chosen
            resume_url = student_profile.resume_url
            if resume :
                resume_url=save_resume(resume,student_profile.user_id)
                if not resume_url:
                    flash('Resume should be a PDF file')
                    return render_template('update_studentprofile.html', student_profile=student_profile)

            student_profile.student_first_name = student_first_name
            student_profile.student_middle_name = student_middle_name
            student_profile.student_last_name = student_last_name
            student_profile.student_mail = student_mail
            student_profile.student_contact = student_contact
            student_profile.student_university = student_university
            student_profile.student_college = student_college
            student_profile.student_qualification = student_qualification
            student_profile.graduation_year = graduation_year
            student_profile.student_course = student_course
            student_profile.student_year_of_study = student_year_of_study
            student_profile.resume_url =resume_url

            db.session.commit()
            flash('Profile updated successfully')
            return redirect(url_for('home'))
    

@app.route('/update_company_profile/<int:company_id>', methods=['GET', 'POST'])
@role_required('Company')
def update_company_profile(company_id):
    company_profile = db.session.get(CompanyProfile, company_id)
    if not company_profile or company_profile.user_id != session['user_id']:
        flash('Invalid company ID')
        return redirect(url_for('home'))
    
    if request.method == 'GET':
        return render_template('update_companyprofile.html', company_profile=company_profile)
    
    if request.method == 'POST':
            company_name = request.form.get('company_name', None)
            company_description = request.form.get('company_description', None)
            company_mail = request.form.get('company_mail', None)
            company_HR_contact = request.form.get('company_HR_contact', None)
            company_website = request.form.get('company_website', None)
            
            if not company_name or not company_mail or not company_HR_contact or not company_website:
                flash('Fill in every field except the description')
                return render_template('update_companyprofile.html', company_profile=company_profile)

            existing_mail= CompanyProfile.query.filter_by(company_mail=company_mail).first()
            if existing_mail and existing_mail.company_id != company_id:
                flash('This email is already associated with another profile')
                return render_template('update_companyprofile.html', company_profile=company_profile)
                

            company_profile.company_name = company_name
            company_profile.company_description = company_description
            company_profile.company_mail = company_mail
            company_profile.company_HR_contact = company_HR_contact
            company_profile.company_website = company_website

            db.session.commit()
            flash('Profile updated successfully')
            return redirect(url_for('home'))

@app.route('/blacklist_user/<int:user_id>', methods=['POST'])
@role_required('Admin')
def blacklist_user(user_id):
    user = db.session.get(User, user_id)
    if not user or user.user_role=='Admin':
        flash('Invalid user ID')
        return redirect(url_for('home'))
    existing_blacklist_entry = Blacklist.query.filter_by(user_id=user_id).first()
    if existing_blacklist_entry:
        flash('User is already blacklisted')
        return redirect(url_for('home'))
    blacklist_entry = Blacklist(user_id=user_id)
    db.session.add(blacklist_entry)
    db.session.commit()
    flash('User blacklisted successfully')
    return redirect(url_for('home'))

@app.route('/remove_blacklist/<int:user_id>', methods=['POST'])
@role_required('Admin')
def remove_blacklist(user_id):
    blacklisted = Blacklist.query.filter_by(user_id=user_id).first()
    if not blacklisted:
        flash('User is not blacklisted')
        return redirect(url_for('home'))
    db.session.delete(blacklisted)
    db.session.commit()
    flash('User removed from blacklist successfully')
    return redirect(url_for('home'))




@app.route('/blacklisted_profiles', methods=['GET'])
@role_required('Admin')
def blacklisted_profiles():
    return render_template('blacklisted_profiles.html',users=User.query.filter(User.user_id==Blacklist.user_id).all())

@app.route('/applied_drives',methods=['GET'])
@role_required('Student')
def applied_drives():
    student=StudentProfile.query.filter_by(user_id=session['user_id']).first()
    applications=[]
    if student:
        applications=Application.query.filter_by(student_id=student.student_id).all()
    return render_template('applied_sdrives.html',applications=applications)

@app.route('/approve_application/<int:application_id>', methods=['POST'])
@role_required('Company')
def approve_application(application_id):
    application=db.session.get(Application,application_id)
    if not application or application.placement_drive.company.user_id != session['user_id']:
        flash('Application not found')
        return redirect(url_for('company_drives'))
    application.application_status="Accepted"
    db.session.commit()
    flash('Student selected')
    return redirect(url_for('company_drives'))

@app.route('/reject_application/<int:application_id>', methods=['POST'])
@role_required('Company')
def reject_application(application_id):
    application=db.session.get(Application,application_id)
    if not application or application.placement_drive.company.user_id != session['user_id']:
        flash('Application not found')
        return redirect(url_for('company_drives'))
    application.application_status="Rejected"
    db.session.commit()
    flash('Student marked as not selected')
    return redirect(url_for('company_drives'))

@app.route('/company_drives',methods=['GET'])
@role_required('Company')
def company_drives():
    company=CompanyProfile.query.filter_by(user_id=session['user_id']).first()
    if not company:
        flash('Add your company details first')
        return redirect(url_for('home'))
    drives=PlacementDrive.query.filter_by(company_id=company.company_id).all()
    return render_template ('company_drives.html',drives=drives)

@app.route('/search',methods=['GET','POST'])
@role_required('Admin', 'Company', 'Student')
def search_query():
    if request.method=="GET":
        return render_template("search.html",users=[],students=[],companies=[],drives=[])
    if request.method=="POST":
        if 'Company' in session.get('user_role', [None]):
            search_query=request.form.get("search")
            by_student=search_by_student(search_query)
            return render_template("search_for_comp.html",students=by_student)
        
        if 'Student' in session.get('user_role', [None]):
            search_query=request.form.get("search")
            by_company=search_by_company(search_query)
            by_drives=search_by_drives(search_query)
            return render_template("search_for_stu.html",companies=by_company,drives=by_drives)
        
        if 'Admin' in session.get('user_role', [None]):
            search_query=request.form.get("search")
            by_user=search_by_user(search_query)
            by_student=search_by_student(search_query)
            by_company=search_by_company(search_query)
            by_drives=search_by_drives(search_query)
            return render_template("search_for_admin.html",companies=by_company,students=by_student,drives=by_drives,users=by_user)
        
    
    

def search_by_user(search):
    userdetails=User.query.filter((User.user_id.ilike(f"%{search}%")) |
                                  (User.user_mail.ilike(f"%{search}%")) |
                                  (User.user_name.ilike(f"%{search}%")) |
                                  (User.user_role.ilike(f"%{search}%"))).all()
    return userdetails

def search_by_student(search):
    students=StudentProfile.query.filter((StudentProfile.student_first_name.ilike(f"%{search}%")) |
                                            (StudentProfile.student_middle_name.ilike(f"%{search}%")) |
                                            (StudentProfile.student_last_name.ilike(f"%{search}%")) |
                                            (StudentProfile.student_college.ilike(f"%{search}%")) |
                                            (StudentProfile.student_qualification.ilike(f"%{search}%")) |
                                            (StudentProfile.student_university.ilike(f"%{search}%"))).all()
    return students

def search_by_company(search):
    companies=CompanyProfile.query.filter((CompanyProfile.company_name.ilike(f"%{search}%")) |
                                          (CompanyProfile.company_id.ilike(f"%{search}%")) |
                                          (CompanyProfile.company_mail.ilike(f"%{search}%")) |
                                          (CompanyProfile.user_id.ilike(f"%{search}%"))).all()
                                          
    return companies               

def search_by_drives(search):
    drives=PlacementDrive.query.filter((PlacementDrive.company_id.ilike(f"%{search}%")) |
                                       (PlacementDrive.placement_drive_id.ilike(f"%{search}%")) |
                                       (PlacementDrive.company_name.ilike(f"%{search}%"))|
                                       (PlacementDrive.job_title.ilike(f"%{search}%"))|
                                       (PlacementDrive.job_location.ilike(f"%{search}%"))|
                                       (PlacementDrive.job_mode.ilike(f"%{search}%")) |
                                       (PlacementDrive.elegibility_criteria.ilike(f"%{search}%"))|
                                       (PlacementDrive.status.ilike(f"%{search}%"))).all()
    return drives

#company see this on searching
@app.route('/search_viewstudents/<int:user_id>')
@role_required('Company', 'Admin')
def search_viewstudents(user_id):
    blacklisted_ids=db.session.query(Blacklist.user_id)
    students=StudentProfile.query.filter(StudentProfile.user_id==user_id,
                                         ~StudentProfile.user_id.in_(blacklisted_ids))
    return render_template('search_viewstudent.html',
                           students=students)

@app.route('/search_viewusers/<int:user_id>')
@role_required('Admin')
def search_viewusers(user_id):
    blacklisted_ids=db.session.query(Blacklist.user_id)
    users=User.query.filter(User.user_id==user_id,~User.user_id.in_(blacklisted_ids))
    return render_template('search_viewusers.html',
                           users=users)

@app.route('/search_aviewstudents/<int:user_id>')
@role_required('Admin')
def search_aviewstudents(user_id):
    blacklisted_ids=db.session.query(Blacklist.user_id)
    students=StudentProfile.query.filter(StudentProfile.user_id==user_id,~StudentProfile.user_id.in_(blacklisted_ids))
    return render_template('search_aviewstudent.html',
                           students=students)

@app.route('/search_viewcompany/<int:user_id>')
@role_required('Student', 'Company', 'Admin')
def search_viewcompany(user_id):
    blacklisted_ids=db.session.query(Blacklist.user_id)
    companies=CompanyProfile.query.filter(CompanyProfile.user_id==user_id,~CompanyProfile.user_id.in_(blacklisted_ids))
    return render_template('search_viewcompany.html',companies=companies)

@app.route('/search_aviewcompany/<int:user_id>')
@role_required('Admin')
def search_aviewcompany(user_id):
    blacklisted_ids=db.session.query(Blacklist.user_id)
    companies=CompanyProfile.query.filter(CompanyProfile.user_id==user_id,~CompanyProfile.user_id.in_(blacklisted_ids))
    return render_template('search_aviewcompany.html',companies=companies)


@app.route('/search_aviewdrive/<int:placement_drive_id>')
@role_required('Admin')
def search_aviewdrive(placement_drive_id):
    drives=PlacementDrive.query.filter_by(placement_drive_id=placement_drive_id).all()
    return render_template('search_aviewdrive.html',drives=drives)


@app.route('/search_viewdrive/<int:placement_drive_id>')
@role_required('Student', 'Admin')
def search_viewdrive(placement_drive_id):
    drives=PlacementDrive.query.filter_by(placement_drive_id=placement_drive_id,is_approved=True).all()
    return render_template('search_viewdrive.html',drives=drives)


# resumes are private: only the student, companies and the admin can open them
@app.route('/resume/<int:student_id>')
@role_required('Student','Company','Admin')
def view_resume(student_id):
    student=db.session.get(StudentProfile,student_id)
    if not student or not student.resume_url:
        abort(404)
    if 'Student' in session['user_role'] and student.user_id != session['user_id']:
        abort(404)
    return send_from_directory(app.config['UPLOAD_FOLDER'],student.resume_url)
