# utils/validators.py
import re

def is_valid_email(email):
    return bool(re.match(r'^[\w\.-]+@[\w\.-]+\.\w{2,}$', email))

def is_valid_username(username):
    return bool(re.match(r'^[a-zA-Z0-9_]{3,30}$', username))

def is_valid_password(password):
    return len(password) >= 6

def is_valid_url(url):
    if not url: return True
    return bool(re.match(r'^https?://.+', url))
