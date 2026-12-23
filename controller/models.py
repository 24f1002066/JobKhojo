from controller.database import db
from datetime import date

class User(db.Model):
    __tablename__ = 'user'
    user_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_mail = db.Column(db.String(100), unique=True, nullable=False)
    user_name = db.Column(db.String(100), nullable=True)
    user_role= db.Column(db.String(100), nullable=False)
    user_password = db.Column(db.String(255), nullable=False)  # hashed
    is_approved = db.Column(db.Boolean, default=False)

    #relationships
    student_profile = db.relationship('StudentProfile', backref='user', lazy=True, uselist=False, cascade="all, delete-orphan")
    company_profile = db.relationship('CompanyProfile', backref='user', lazy=True, uselist=False, cascade="all, delete-orphan")
    roles = db.relationship('Role', secondary='userrole', back_populates='users',viewonly=True, lazy=True)

    def __repr__(self):
        return f"<User {self.user_mail}>"
    

class Role(db.Model):
    __tablename__ = 'role'
    role_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(50), nullable=False)

    users = db.relationship('User', secondary='userrole', back_populates='roles',viewonly=True, lazy=True)

    def __repr__(self):
        return f"<Role {self.name}>"
    
class UserRole(db.Model):
    __tablename__ = 'userrole'
    user_id = db.Column(db.Integer, db.ForeignKey('user.user_id'), primary_key=True, nullable=False)
    role_id = db.Column(db.Integer, db.ForeignKey('role.role_id'), primary_key=True, nullable=False)

    #relationships
    user = db.relationship('User', backref=db.backref('user_roles', overlaps="roles,users", cascade="all, delete-orphan"), lazy=True)
    role = db.relationship('Role', backref=db.backref('user_roles', overlaps="roles,users"), lazy=True)

class CompanyProfile(db.Model):
    __tablename__ = 'companyprofile'
    company_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.user_id'), nullable=False)
    company_name = db.Column(db.String(100), nullable=False)
    company_mail = db.Column(db.String(100), unique=True, nullable=False)
    company_description = db.Column(db.Text, nullable=True)
    company_HR_contact = db.Column(db.String(10), nullable=True)
    company_website = db.Column(db.String(100), nullable=True)
    role_id = db.Column(db.Integer, db.ForeignKey('role.role_id'), nullable=False)
    
    #relationships
    placement_drives = db.relationship('PlacementDrive', backref='company', lazy=True, cascade="all, delete-orphan")

    def __repr__(self):
        return f"<CompanyProfile {self.company_name}>"
    
class StudentProfile(db.Model):
    __tablename__ = 'studentprofile'
    student_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.user_id'), nullable=False)
    student_first_name = db.Column(db.String(100), nullable=False)
    student_middle_name = db.Column(db.String(100), nullable=False)
    student_last_name = db.Column(db.String(100), nullable=False)
    student_mail = db.Column(db.String(100), unique=True, nullable=False)
    student_contact = db.Column(db.String(10), unique=True)
    student_university = db.Column(db.String(100), nullable=False)
    student_college = db.Column(db.String(100), nullable=False)
    student_qualification = db.Column(db.String(100), nullable=False)
    graduation_year = db.Column(db.String(4), nullable=False)
    student_course = db.Column(db.String(100), nullable=False)
    student_year_of_study = db.Column(db.String(10), nullable=False)
    resume_url = db.Column(db.String(200))
    role_id = db.Column(db.Integer, db.ForeignKey('role.role_id'), nullable=False)
    
    #relationships
    applications = db.relationship('Application', backref='student', lazy=True,cascade="all, delete-orphan")

    def __repr__(self):
        return f"<StudentProfile {self.student_first_name} {self.student_middle_name} {self.student_last_name}>"

class PlacementDrive(db.Model):
    __tablename__ = 'placement_drive'
    placement_drive_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companyprofile.company_id'), nullable=False)
    company_name=db.Column(db.String(100),nullable=False)
    job_title = db.Column(db.String(100), nullable=False)
    job_mode = db.Column(db.String(20), nullable=False)  # on-campus, off-campus
    job_location = db.Column(db.String(100), nullable=False)
    elegibility_criteria = db.Column(db.Text, nullable=False)
    drive_description = db.Column(db.Text, nullable=True)
    drive_date = db.Column(db.String(50), nullable=False)
    is_approved = db.Column(db.Boolean, default=False)
    status = db.Column(db.String(20), nullable=False)  # upcoming, ongoing, completed
    
    #relationships
    applications = db.relationship('Application', backref='placement_drive', lazy=True, cascade="all, delete-orphan")

    def __repr__(self):
        return f"<PlacementDrive {self.job_title}>"
    
class Application(db.Model):
    __tablename__ = 'application'
    application_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    placement_drive_id = db.Column(db.Integer, db.ForeignKey('placement_drive.placement_drive_id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('studentprofile.student_id'), nullable=False)
    application_date = db.Column(db.Date,default=date.today)
    application_status = db.Column(db.String(20),default="applied")  # applied, shortlisted, rejected, accepted
    
    def __repr__(self):
        return f"<Application {self.application_id} - Drive {self.placement_drive_id} - Student {self.student_id}>"


class Blacklist (db.Model):
    __tablename__ = 'blacklist'
    blacklist_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.user_id'), nullable=False)
    

    user = db.relationship('User', backref=db.backref('blacklist_entry', uselist=False, cascade="all, delete-orphan"), lazy=True)

    def __repr__(self):
        return f"<Blacklist User {self.user_id}>"