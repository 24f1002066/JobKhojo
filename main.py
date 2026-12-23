from flask import Flask, render_template
from werkzeug.security import generate_password_hash
from controller.database import db
from controller.config import config
from controller.models import *

app=Flask(__name__,template_folder='template',static_folder='static')
app.config.from_object(config)
db.init_app(app)

with app.app_context():
    db.create_all()    
    
    admin_role=Role.query.filter_by(name='Admin').first()
    if not admin_role:
        admin_role=Role(name='Admin')
        db.session.add(admin_role)

    student_role=Role.query.filter_by(name='Student').first()
    if not student_role:
        student_role=Role(name='Student')
        db.session.add(student_role)
    
    company_role=Role.query.filter_by(name='Company').first()
    if not company_role:
        company_role=Role(name='Company')
        db.session.add(company_role)

    admin_user=User.query.filter_by(user_mail='admin@gmail.com').first()
    if not admin_user:
        admin_user=User(user_mail='admin@gmail.com', user_password=generate_password_hash(app.config['ADMIN_PASSWORD']), user_name='Admin',user_role='Admin',is_approved=True)
        db.session.add(admin_user)
        
        
        admin_role=Role.query.filter_by(name='Admin').first()
        role_id=admin_role.role_id
        

        userrole=UserRole(user_id=admin_user.user_id,role_id=role_id)
        db.session.add(userrole)

    # older databases have plain text passwords, hash them once
    for user in User.query.all():
        if not user.user_password.startswith(('scrypt:', 'pbkdf2:')):
            user.user_password=generate_password_hash(user.user_password)

    db.session.commit()

from controller.auth_routes import *
from controller.routes import *

if __name__=='__main__':
    app.run()