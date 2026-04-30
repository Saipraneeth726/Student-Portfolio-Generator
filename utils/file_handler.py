# utils/file_handler.py — File upload helpers
import os, uuid
from werkzeug.utils import secure_filename
from flask import current_app

ALLOWED = {'png','jpg','jpeg','gif','webp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.',1)[1].lower() in ALLOWED

def save_upload(file, subfolder=''):
    """Save an uploaded file; return relative path from static/ or None."""
    if not file or not file.filename: return None
    if not allowed_file(file.filename): return None
    ext  = file.filename.rsplit('.',1)[1].lower()
    name = secure_filename(f"{uuid.uuid4().hex}.{ext}")
    folder = os.path.join(current_app.config['UPLOAD_FOLDER'], subfolder)
    os.makedirs(folder, exist_ok=True)
    file.save(os.path.join(folder, name))
    path = f"uploads/{subfolder}/{name}" if subfolder else f"uploads/{name}"
    return path.replace('//', '/')

def delete_file(rel_path):
    if not rel_path: return
    try:
        full = os.path.join(current_app.static_folder, rel_path)
        if os.path.exists(full): os.remove(full)
    except Exception: pass
