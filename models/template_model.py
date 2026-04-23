# models/template_model.py
from models.db import mysql

def get_all_templates():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM templates WHERE is_active=1 ORDER BY id")
    rows = cur.fetchall(); cur.close(); return rows

def get_template_by_id(tid):
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM templates WHERE id=%s AND is_active=1", (tid,))
    t = cur.fetchone(); cur.close(); return t
