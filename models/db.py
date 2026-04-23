# models/db.py — MySQL connection
from flask_mysqldb import MySQL

mysql = MySQL()

def init_db(app):
    app.config['MYSQL_HOST']        = app.config.get('MYSQL_HOST',     'localhost')
    app.config['MYSQL_USER']        = app.config.get('MYSQL_USER',     'root')
    app.config['MYSQL_PASSWORD']    = app.config.get('MYSQL_PASSWORD', '')
    app.config['MYSQL_DB']          = app.config.get('MYSQL_DB',       'student_portfolio_db')
    app.config['MYSQL_PORT']        = app.config.get('MYSQL_PORT',     3306)
    app.config['MYSQL_CURSORCLASS'] = 'DictCursor'
    mysql.init_app(app)
    return mysql
