# models/user_model.py — User CRUD
from models.db import mysql

def create_user(full_name, username, email, password_hash):
    cur = mysql.connection.cursor()
    cur.execute("INSERT INTO users (full_name,username,email,password_hash) VALUES (%s,%s,%s,%s)",
                (full_name, username, email, password_hash))
    mysql.connection.commit()
    uid = cur.lastrowid
    cur.close()
    return uid

def get_user_by_username(username):
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM users WHERE username=%s", (username,))
    u = cur.fetchone(); cur.close(); return u

def get_user_by_id(user_id):
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM users WHERE id=%s", (user_id,))
    u = cur.fetchone(); cur.close(); return u

def username_exists(username):
    cur = mysql.connection.cursor()
    cur.execute("SELECT id FROM users WHERE username=%s", (username,))
    r = cur.fetchone(); cur.close(); return r is not None

def email_exists(email):
    cur = mysql.connection.cursor()
    cur.execute("SELECT id FROM users WHERE email=%s", (email,))
    r = cur.fetchone(); cur.close(); return r is not None
