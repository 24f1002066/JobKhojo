# Job Khojo

A campus placement portal. Companies post placement drives, students apply, and an admin approves both. My project for Modern Application Development I (MAD-1) in the BS Data Science programme at IIT Madras.

![Open drives for students](screenshots/jobkhojo-student.jpg)

## Who can do what

| Role | What they do |
|---|---|
| Student | Create a profile, upload a resume, apply to open drives and see the result |
| Company | Register, post drives after approval, open resumes, select or reject applicants |
| Admin | Approve companies and drives, see every application, search and blacklist accounts |

## Screens

| Company | Admin |
|---|---|
| ![Applicants](screenshots/jobkhojo-company.jpg) | ![Admin dashboard](screenshots/jobkhojo-admin.jpg) |

The names and companies in the screenshots are made up.

## Built with

Python, Flask, Flask-SQLAlchemy, SQLite, Jinja2 and Bootstrap

## Run it

```bash
pip install -r requirements.txt
python main.py
```

Open http://127.0.0.1:5000. The database and an admin account (`admin@gmail.com`) are created on the first run. Set these before the first run if other people will use it:

| Variable | What it is for |
|---|---|
| `ADMIN_PASSWORD` | Password for the admin account. The default is only for local testing |
| `SECRET_KEY` | Keeps users logged in after the server restarts |

## Database

Eight tables: User, Role, UserRole, StudentProfile, CompanyProfile, PlacementDrive, Application and Blacklist.

## Access and safety

- Passwords are stored as hashes
- Each page checks the role, and students and companies can change only their own data
- Resumes must be PDF files and open only for the student, companies and the admin
- Actions that change data use POST requests
