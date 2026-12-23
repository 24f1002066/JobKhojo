import os
import secrets

BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))


class config:
    # set SECRET_KEY to stay logged in after the server restarts
    SECRET_KEY = os.environ.get('SECRET_KEY') or secrets.token_hex(32)
    ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'admin12')
    SQLALCHEMY_DATABASE_URI = 'sqlite:///placement_portal.sqlite3'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SESSION_COOKIE_SAMESITE = 'Lax'
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
