# app.py — Main Flask Application
import os
from flask import Flask, render_template, redirect, url_for, session
from config import Config
from models.db import init_db
from routes.auth_routes import auth_bp
from routes.dashboard_routes import dashboard_bp
from routes.portfolio_routes import portfolio_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    init_db(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(portfolio_bp)

    @app.route('/')
    def index():
        if 'user_id' in session:
            return redirect(url_for('dashboard.dashboard'))
        return render_template('index.html')

    @app.errorhandler(404)
    def not_found(e): return render_template('404.html'), 404

    @app.errorhandler(500)
    def server_error(e): return render_template('500.html'), 500

    @app.template_filter('tags_list')
    def tags_list_filter(s):
        """Convert comma-separated string to list of stripped tags."""
        if not s: return []
        return [t.strip() for t in s.split(',') if t.strip()]

    @app.template_filter('nl2br')
    def nl2br(s):
        if s: return s.replace('\n','<br>')
        return ''

    return app

app = create_app()

if __name__ == '__main__':
    app.run(debug=app.config['DEBUG'], host='0.0.0.0', port=5000)
