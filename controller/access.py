from functools import wraps
from flask import flash, redirect, session, url_for


# use below @app.route, for example @role_required('Admin') or @role_required('Company', 'Admin')
def role_required(*allowed):
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            if 'user_id' not in session:
                flash('Please log in first')
                return redirect(url_for('login'))
            if not any(role in session.get('user_role', []) for role in allowed):
                flash('You are not authorized to access this page')
                return redirect(url_for('home'))
            return view(*args, **kwargs)
        return wrapper
    return decorator
