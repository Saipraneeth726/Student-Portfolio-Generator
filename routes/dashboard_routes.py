# routes/dashboard_routes.py
from flask import Blueprint, render_template, session, redirect, url_for, flash
from models.user_model import get_user_by_id
from models.portfolio_model import get_portfolios_by_user
from functools import wraps

dashboard_bp = Blueprint('dashboard', __name__)

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login first.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated

@dashboard_bp.route('/dashboard')
@login_required
def dashboard():
    user       = get_user_by_id(session['user_id'])
    portfolios = get_portfolios_by_user(session['user_id'])
    return render_template('dashboard.html', user=user, portfolios=portfolios)
