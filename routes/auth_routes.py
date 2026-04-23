# routes/auth_routes.py
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models.user_model import create_user, get_user_by_username, username_exists, email_exists
from utils.password_utils import hash_password, verify_password
from utils.validators import is_valid_email, is_valid_username, is_valid_password

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET','POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('dashboard.dashboard'))
    if request.method == 'POST':
        full_name = request.form.get('full_name','').strip()
        username  = request.form.get('username','').strip().lower()
        email     = request.form.get('email','').strip().lower()
        password  = request.form.get('password','')
        confirm   = request.form.get('confirm_password','')
        errors = []
        if len(full_name) < 2:        errors.append("Full name too short.")
        if not is_valid_username(username): errors.append("Username: 3–30 chars, letters/numbers/underscores.")
        if not is_valid_email(email):  errors.append("Invalid email address.")
        if not is_valid_password(password): errors.append("Password must be ≥ 6 characters.")
        if password != confirm:        errors.append("Passwords do not match.")
        if username_exists(username):  errors.append("Username already taken.")
        if email_exists(email):        errors.append("Email already registered.")
        if errors:
            for e in errors: flash(e, 'danger')
            return render_template('register.html', full_name=full_name, username=username, email=email)
        uid = create_user(full_name, username, email, hash_password(password))
        session['user_id']  = uid
        session['username'] = username
        session['full_name']= full_name
        flash('Account created! Build your first portfolio.', 'success')
        return redirect(url_for('dashboard.dashboard'))
    return render_template('register.html')

@auth_bp.route('/login', methods=['GET','POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('dashboard.dashboard'))
    if request.method == 'POST':
        username = request.form.get('username','').strip().lower()
        password = request.form.get('password','')
        user = get_user_by_username(username)
        if not user or not verify_password(password, user['password_hash']):
            flash('Invalid username or password.', 'danger')
            return render_template('login.html', username=username)
        session['user_id']  = user['id']
        session['username'] = user['username']
        session['full_name']= user['full_name']
        flash(f"Welcome back, {user['full_name']}!", 'success')
        return redirect(url_for('dashboard.dashboard'))
    return render_template('login.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('Logged out.', 'info')
    return redirect(url_for('auth.login'))
