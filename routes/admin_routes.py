# routes/admin_routes.py — Admin Portal Routes (fixed)
from flask import (Blueprint, render_template, request, redirect,
                   url_for, session, flash)
from functools import wraps
from models.admin_model import (
    get_admin_by_username,
    get_all_users_with_stats, get_user_detail, admin_delete_user,
    get_site_stats, get_recent_logs, get_logs_for_user,
    get_user_uploads, get_portfolios_for_admin
)
from utils.password_utils import verify_password

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


# ── Admin login required ─────────────────────────────────────
def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('admin_id'):
            flash('Admin login required.', 'warning')
            return redirect(url_for('admin.login'))
        return f(*args, **kwargs)
    return decorated


# ── Login ────────────────────────────────────────────────────
@admin_bp.route('/login', methods=['GET', 'POST'])
def login():
    if session.get('admin_id'):
        return redirect(url_for('admin.dashboard'))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        admin    = get_admin_by_username(username)
        if not admin or not verify_password(password, admin['password_hash']):
            flash('Invalid admin credentials.', 'danger')
            return render_template('admin/login.html')
        session['admin_id']       = admin['id']
        session['admin_username'] = admin['username']
        flash(f"Welcome, {admin['username']}!", 'success')
        return redirect(url_for('admin.dashboard'))
    return render_template('admin/login.html')


# ── Logout ───────────────────────────────────────────────────
@admin_bp.route('/logout')
def logout():
    session.pop('admin_id', None)
    session.pop('admin_username', None)
    flash('Admin logged out.', 'info')
    return redirect(url_for('admin.login'))


# ── Dashboard ────────────────────────────────────────────────
@admin_bp.route('/')
@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    stats       = get_site_stats()
    users       = get_all_users_with_stats()
    recent_logs = get_recent_logs(limit=20)
    return render_template('admin/dashboard.html',
                           stats=stats, users=users,
                           recent_logs=recent_logs)


# ── All Users ────────────────────────────────────────────────
@admin_bp.route('/users')
@admin_required
def users():
    search    = request.args.get('q', '').strip()
    all_users = get_all_users_with_stats()
    if search:
        s = search.lower()
        all_users = [u for u in all_users if
                     s in (u.get('username') or '').lower() or
                     s in (u.get('email') or '').lower() or
                     s in (u.get('full_name') or '').lower()]
    return render_template('admin/users.html', users=all_users, search=search)


# ── User Detail ──────────────────────────────────────────────
@admin_bp.route('/users/<int:user_id>')
@admin_required
def user_detail(user_id):
    user = get_user_detail(user_id)
    if not user:
        flash('User not found.', 'danger')
        return redirect(url_for('admin.users'))
    # Use admin-specific portfolio query (has template_name always)
    portfolios = get_portfolios_for_admin(user_id)
    logs       = get_logs_for_user(user_id, limit=50)
    uploads    = get_user_uploads(user_id)
    return render_template('admin/user_detail.html',
                           user=user,
                           portfolios=portfolios,
                           logs=logs,
                           uploads=uploads)


# ── Delete User ──────────────────────────────────────────────
@admin_bp.route('/users/<int:user_id>/delete', methods=['POST'])
@admin_required
def delete_user(user_id):
    user = get_user_detail(user_id)
    if not user:
        flash('User not found.', 'danger')
        return redirect(url_for('admin.users'))
    # Clean up files from disk first
    try:
        from utils.file_handler import delete_file
        from models.portfolio_model import (get_portfolios_by_user,
                                            get_all_images_for_portfolio)
        for p in get_portfolios_by_user(user_id):
            for img in get_all_images_for_portfolio(p['id']):
                delete_file(img['image_path'])
            if p.get('profile_photo'):
                delete_file(p['profile_photo'])
    except Exception:
        pass  # Don't block deletion if file cleanup fails
    if admin_delete_user(user_id):
        flash(f"User '{user['username']}' deleted successfully.", 'success')
    else:
        flash('Could not delete user.', 'danger')
    return redirect(url_for('admin.users'))


# ── Activity Logs ────────────────────────────────────────────
@admin_bp.route('/logs')
@admin_required
def logs():
    recent_logs = get_recent_logs(limit=200)
    return render_template('admin/logs.html', logs=recent_logs)
