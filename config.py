# ============================================================
# config.py — Application Configuration
# ============================================================
# ⚠️  EDIT REQUIRED: Set your MySQL password on line marked below
# ============================================================

import os

class Config:
    # ── Secret Key ─────────────────────────────────────────
    # ⚠️  EDIT: Change this to any random string before deploying
    SECRET_KEY = os.environ.get('SECRET_KEY', 'sai')

    # ── MySQL Database ──────────────────────────────────────
    # ⚠️  EDIT: Set your MySQL credentials here
    MYSQL_HOST     = os.environ.get('MYSQL_HOST',     'localhost')
    MYSQL_USER     = os.environ.get('MYSQL_USER',     'root')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', 'sai0926')  # ← EDIT THIS
    MYSQL_DB       = os.environ.get('MYSQL_DB',       'student_portfolio_db')
    MYSQL_PORT     = int(os.environ.get('MYSQL_PORT', 3306))

    # ── File Uploads ────────────────────────────────────────
    UPLOAD_FOLDER       = os.path.join(os.path.dirname(__file__), 'static', 'uploads')
    ALLOWED_EXTENSIONS  = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    MAX_CONTENT_LENGTH  = 10 * 1024 * 1024   # 10 MB

    # ── Debug ───────────────────────────────────────────────
    # ⚠️  EDIT: Set to False in production
    DEBUG = os.environ.get('DEBUG', 'True') == 'True'
