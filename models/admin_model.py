# models/admin_model.py — Admin + IP Log + Password Reset CRUD
from models.db import mysql
import secrets
from datetime import datetime, timedelta
from flask import current_app


# ── Admin Auth ───────────────────────────────────────────────

def get_admin_by_username(username):
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM admins WHERE username=%s", (username,))
    a = cur.fetchone(); cur.close(); return a

def get_admin_by_id(aid):
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM admins WHERE id=%s", (aid,))
    a = cur.fetchone(); cur.close(); return a

def create_admin(username, email, password_hash):
    cur = mysql.connection.cursor()
    cur.execute("INSERT INTO admins (username,email,password_hash) VALUES (%s,%s,%s)",
                (username, email, password_hash))
    mysql.connection.commit(); aid = cur.lastrowid; cur.close(); return aid


# ── User management ──────────────────────────────────────────

def get_all_users_with_stats():
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT u.*,
               COUNT(DISTINCT p.id)  AS portfolio_count,
               COUNT(DISTINCT pr.id) AS project_count,
               MAX(l.created_at)     AS last_login,
               (SELECT ip_address FROM login_logs
                WHERE user_id=u.id AND action='register'
                ORDER BY id ASC LIMIT 1) AS register_ip,
               (SELECT ip_address FROM login_logs
                WHERE user_id=u.id
                ORDER BY id DESC LIMIT 1) AS last_ip
        FROM users u
        LEFT JOIN portfolios p  ON p.user_id = u.id
        LEFT JOIN projects pr   ON pr.portfolio_id = p.id
        LEFT JOIN login_logs l  ON l.user_id = u.id
        GROUP BY u.id, u.full_name, u.username, u.email,
                 u.password_hash, u.created_at
        ORDER BY u.created_at DESC
    """)
    rows = cur.fetchall(); cur.close(); return rows

def get_user_detail(user_id):
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM users WHERE id=%s", (user_id,))
    u = cur.fetchone(); cur.close(); return u

def admin_delete_user(user_id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM users WHERE id=%s", (user_id,))
    mysql.connection.commit(); n = cur.rowcount; cur.close(); return n > 0

def get_site_stats():
    cur = mysql.connection.cursor()
    cur.execute("SELECT COUNT(*) AS cnt FROM users")
    total_users = cur.fetchone()['cnt']
    cur.execute("SELECT COUNT(*) AS cnt FROM portfolios")
    total_portfolios = cur.fetchone()['cnt']
    cur.execute("SELECT COUNT(*) AS cnt FROM projects")
    total_projects = cur.fetchone()['cnt']
    cur.execute("SELECT COUNT(*) AS cnt FROM project_images")
    total_images = cur.fetchone()['cnt']
    cur.execute("SELECT COUNT(*) AS cnt FROM users WHERE created_at >= NOW() - INTERVAL 7 DAY")
    new_users_week = cur.fetchone()['cnt']
    cur.close()
    return {
        'total_users':      total_users,
        'total_portfolios': total_portfolios,
        'total_projects':   total_projects,
        'total_images':     total_images,
        'new_users_week':   new_users_week,
    }

def get_portfolios_for_admin(user_id):
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT p.id, p.title, p.display_name, p.is_finalized,
               p.created_at, p.updated_at,
               COALESCE(t.template_name, 'No Template') AS template_name
        FROM portfolios p
        LEFT JOIN templates t ON p.template_id = t.id
        WHERE p.user_id = %s
        ORDER BY p.updated_at DESC
    """, (user_id,))
    rows = cur.fetchall(); cur.close(); return rows


# ── IP / Login Logs ──────────────────────────────────────────

def log_action(user_id, ip_address, user_agent, action='login'):
    cur = mysql.connection.cursor()
    cur.execute("""INSERT INTO login_logs (user_id,ip_address,user_agent,action)
                   VALUES (%s,%s,%s,%s)""",
                (user_id, ip_address, (user_agent or '')[:512], action))
    mysql.connection.commit(); cur.close()

def get_logs_for_user(user_id, limit=50):
    cur = mysql.connection.cursor()
    cur.execute("""SELECT * FROM login_logs WHERE user_id=%s
                   ORDER BY created_at DESC LIMIT %s""", (user_id, limit))
    rows = cur.fetchall(); cur.close(); return rows

def get_recent_logs(limit=100):
    cur = mysql.connection.cursor()
    cur.execute("""SELECT l.*, u.username, u.full_name
                   FROM login_logs l
                   JOIN users u ON l.user_id=u.id
                   ORDER BY l.created_at DESC LIMIT %s""", (limit,))
    rows = cur.fetchall(); cur.close(); return rows

def get_user_uploads(user_id):
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT pi.id, pi.image_path, pi.is_primary,
               pr.title AS project_title,
               p.title  AS portfolio_title
        FROM project_images pi
        JOIN projects pr    ON pi.project_id   = pr.id
        JOIN portfolios p   ON pr.portfolio_id = p.id
        WHERE p.user_id = %s
        ORDER BY pi.id DESC
    """, (user_id,))
    images = cur.fetchall()
    cur.execute("""SELECT profile_photo, title
                   FROM portfolios
                   WHERE user_id=%s AND profile_photo IS NOT NULL
                   AND profile_photo != ''""", (user_id,))
    photos = cur.fetchall()
    cur.close()
    return {'project_images': images, 'profile_photos': photos}


# ── Password Reset Tokens ────────────────────────────────────

def create_reset_token(user_id):
    """
    Generate a secure token.
    FIX: Use MySQL NOW() for expires_at instead of Python datetime.utcnow()
    so there is NO timezone mismatch between Python and MySQL.
    """
    token   = secrets.token_urlsafe(64)
    minutes = current_app.config.get('RESET_TOKEN_EXPIRY_MINUTES', 30)

    cur = mysql.connection.cursor()

    # Invalidate all old unused tokens for this user
    cur.execute(
        "UPDATE password_reset_tokens SET used=1 WHERE user_id=%s AND used=0",
        (user_id,)
    )

    # Use MySQL's NOW() + INTERVAL so timezone is always consistent
    cur.execute(
        """INSERT INTO password_reset_tokens (user_id, token, expires_at)
           VALUES (%s, %s, NOW() + INTERVAL %s MINUTE)""",
        (user_id, token, minutes)
    )

    mysql.connection.commit()
    cur.close()
    return token


def get_valid_token(token):
    """
    FIX: Compare expires_at with MySQL NOW() — same timezone always.
    """
    cur = mysql.connection.cursor()
    cur.execute(
        """SELECT * FROM password_reset_tokens
           WHERE token = %s
             AND used = 0
             AND expires_at > NOW()""",
        (token,)
    )
    row = cur.fetchone()
    cur.close()
    return row


def mark_token_used(token):
    cur = mysql.connection.cursor()
    cur.execute("UPDATE password_reset_tokens SET used=1 WHERE token=%s", (token,))
    mysql.connection.commit(); cur.close()


def get_user_by_email_for_reset(email):
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM users WHERE email=%s", (email,))
    u = cur.fetchone(); cur.close(); return u


def update_user_password(user_id, new_hash):
    cur = mysql.connection.cursor()
    cur.execute("UPDATE users SET password_hash=%s WHERE id=%s", (new_hash, user_id))
    mysql.connection.commit(); cur.close()