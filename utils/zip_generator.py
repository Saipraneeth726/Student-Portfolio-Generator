# utils/zip_generator.py
# ============================================================
# Generates a fully static portfolio ZIP that works locally
# and can be deployed to GitHub Pages / Netlify.
# ============================================================

import os, io, re, shutil, zipfile
from flask import render_template, current_app


def _read_static(rel_path):
    """Read a static file as bytes."""
    full = os.path.join(current_app.static_folder, rel_path)
    if os.path.exists(full):
        with open(full, 'rb') as f:
            return f.read()
    return None


def _rewrite_paths(html: str) -> str:
    """
    Rewrite all Flask/Jinja static paths in rendered HTML to local relative paths.
    After render_template Jinja is gone; we only need to fix URL prefixes.
    """
    # /static/css/  →  css/
    html = re.sub(r'(?:https?://[^/]+)?/static/css/', 'css/', html)
    # /static/js/   →  js/
    html = re.sub(r'(?:https?://[^/]+)?/static/js/', 'js/', html)
    # /static/uploads/ → images/
    html = re.sub(r'(?:https?://[^/]+)?/static/uploads/', 'images/', html)
    # /static/images/ → images/
    html = re.sub(r'(?:https?://[^/]+)?/static/images/', 'images/', html)
    return html


def generate_portfolio_zip(portfolio, projects, project_images_map, user, template_file):
    """
    Build a static portfolio ZIP in memory and return as BytesIO.

    Args:
        portfolio:          dict row from portfolios table
        projects:           list of dicts from projects table
        project_images_map: dict { project_id: [image_row, ...] }
        user:               dict row from users table
        template_file:      e.g. 'template1.html'

    Returns:
        BytesIO of the ZIP file
    """
    # ── 1. Render the static HTML ────────────────────────────
    html = render_template(
        f"portfolio_templates/{template_file}",
        portfolio=portfolio,
        projects=projects,
        project_images_map=project_images_map,
        user=user,
        standalone=True,       # tells template to use local paths
    )
    html = _rewrite_paths(html)

    # ── 2. Build ZIP in memory ───────────────────────────────
    zip_buffer = io.BytesIO()

    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zf:

        # index.html
        zf.writestr('portfolio/index.html', html.encode('utf-8'))

        # ── CSS ──────────────────────────────────────────────
        for css_file in ['main.css', 'portfolio.css']:
            data = _read_static(f'css/{css_file}')
            if data:
                zf.writestr(f'portfolio/css/{css_file}', data)

        # ── JS ───────────────────────────────────────────────
        for js_file in ['main.js']:
            data = _read_static(f'js/{js_file}')
            if data:
                zf.writestr(f'portfolio/js/{js_file}', data)

        # ── Profile photo ─────────────────────────────────────
        if portfolio.get('profile_photo'):
            photo_data = _read_static(portfolio['profile_photo'])
            if photo_data:
                ext = portfolio['profile_photo'].rsplit('.',1)[-1]
                zf.writestr(f'portfolio/images/profile.{ext}', photo_data)

        # ── Project images ────────────────────────────────────
        for proj_id, images in project_images_map.items():
            for img in images:
                img_data = _read_static(img['image_path'])
                if img_data:
                    filename = os.path.basename(img['image_path'])
                    zf.writestr(f'portfolio/images/{filename}', img_data)

        # ── README ────────────────────────────────────────────
        readme = (
            "# Portfolio\n\n"
            "This is your generated portfolio website.\n\n"
            "## How to use\n"
            "1. Open `index.html` in any browser — it works offline!\n"
            "2. Deploy to GitHub Pages: push this folder to a GitHub repo, "
            "enable Pages in Settings → Pages → Branch: main / root.\n"
            "3. Deploy to Netlify: drag and drop this folder onto netlify.com/drop\n\n"
            "No backend required.\n"
        )
        zf.writestr('portfolio/README.md', readme.encode('utf-8'))

    zip_buffer.seek(0)
    return zip_buffer
