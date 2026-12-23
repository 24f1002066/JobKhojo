from main import app
from flask import flash, render_template, session,redirect,url_for,request
from werkzeug.security import check_password_hash, generate_password_hash
from controller.access import role_required
from controller.models import *

# a deleted or blacklisted user should not stay logged in
@app.before_request
def check_session_user():
    if 'user_id' not in session:
        return
    user = db.session.get(User, session['user_id'])
    if not user or user.blacklist_entry:
        session.clear()
        flash('Please log in again')
        return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        #check if user is already logged in, then redirect to dashboard
        if 'user_email' in session:
            flash('You are already logged in')
            return redirect(url_for('home'))  #home page or dashboard
        return render_template('login.html')
    
    if request.method == 'POST':
        email = request.form.get('email', None)
        password = request.form.get('password', None)

        #data validation
        if not email or not password:
            flash('Email and password are required')
            return render_template('login.html')

        if '@' not in email:
            flash('Invalid email format')
            return render_template('login.html')

        #check if user exists in database
        user = User.query.filter_by(user_mail=email).first()
        if not user:
            flash('User does not exist. Please register.')
            return render_template('login.html')

        if not check_password_hash(user.user_password, password):
            flash('Incorrect password')
            return render_template('login.html')
        
        if user.is_approved==False:
            flash('Approval Pending')
            return render_template('login.html')
        
        
        
        Blacklist_entry = Blacklist.query.filter_by(user_id=user.user_id).first()
        if Blacklist_entry:
            flash('Your account has been blacklisted. Please contact support for more information.')
            return render_template('login.html')

        session['user_email'] = user.user_mail
        session['user_role'] = [role.name for role in user.roles]
        session['user_id'] = user.user_id

    
        flash('Login successful')
        return redirect(url_for('home'))
    
@app.route('/logout')
def logout():
    if 'user_email' not in session:
        flash('You are not logged in')
        return redirect(url_for('login'))
    
    session.clear()

    flash('You have been logged out')
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'GET':
        return render_template('register.html')
    
    if request.method == 'POST':
        email = request.form.get('email', None)
        username = request.form.get('username', None)
        password = request.form.get('password', None)
        confirm_password = request.form.get('confirm_password', None)
        Roless = request.form.get('role', None)

        # data validation
        if not email or not username or not password or not confirm_password or not Roless:
            flash('All fields are required')
            return render_template('register.html')

        if '@' not in email:
            flash('Invalid email format')
            return render_template('register.html')

        
        if len(password) < 8:
            flash('Password should be minimum 8 characters long') 
            return render_template('register.html')

        # if not any(char.isdigit() for char in password):
        #     flash('Password should contain at least one digit')
        #     return render_template('register.html')
        
        # if not any(char.isalpha() for char in password):
        #     flash('Password should contain at least one letter')
        #     return render_template('register.html')
        
        # if not any(char.isupper() for char in password):
        #     flash('Password should contain at least one uppercase letter')
        #     return render_template('register.html')
        
        if password != confirm_password:
            flash('Passwords do not match')
            return render_template('register.html')

        if Roless == 'Student':
            is_approved=True
        else:
            is_approved=False
        
        #check if user already exists in database
        user= User.query.filter_by(user_mail=email).first()
        if user:
            flash('User already exists. Please login, or use a different email to register.')
            return render_template('register.html')

        role= Role.query.filter_by(name=Roless).first()
        if not role or Roless not in ('Student', 'Company'):
            flash('Invalid role selected')
            return render_template('register.html')
        
        user = User(user_mail=email, user_name=username, user_password=generate_password_hash(password),user_role=Roless,is_approved=is_approved)
        db.session.add(user)
        db.session.commit()  
        
        user_role = UserRole(user_id=user.user_id, role_id=role.role_id)
        db.session.add(user_role)
        db.session.commit()

        flash('Registration successful. Please login.')
        return redirect(url_for('login'))
    
@app.route('/approve_user/<int:user_id>', methods=['POST'])
@role_required('Admin')
def approve_user(user_id):
    user = db.session.get(User, user_id)
    if user:
        user.is_approved = True
        db.session.commit()
        flash('Company approved')
    else:
        flash('User not found')
    return redirect(url_for('home'))

@app.route('/reject_user/<int:user_id>', methods=['POST'])
@role_required('Admin')
def reject_user(user_id):
    user = db.session.get(User, user_id)
    if not user or user.user_role != 'Company' or user.is_approved:
        flash('Only companies waiting for approval can be rejected')
        return redirect(url_for('home'))
    db.session.delete(user)
    db.session.commit()
    flash('Company rejected')
    return redirect(url_for('approve_users'))
