# routes/portfolio_routes.py
from flask import (Blueprint, render_template, request, redirect,
                   url_for, session, flash, jsonify, send_file, Response)
from models.portfolio_model import (
    create_portfolio, get_portfolio_by_id, get_portfolios_by_user,
    update_portfolio, delete_portfolio, duplicate_portfolio,
    calculate_completion,
    create_project, get_projects_by_portfolio, get_project_by_id,
    update_project, delete_project,
    add_project_image, get_images_by_project, get_primary_image,
    delete_project_image, get_all_images_for_portfolio
)
from models.template_model import get_all_templates, get_template_by_id
from models.user_model import get_user_by_id
from utils.file_handler import save_upload, delete_file
from utils.zip_generator import generate_portfolio_zip
from routes.dashboard_routes import login_required

portfolio_bp = Blueprint('portfolio', __name__)


# ── helpers ─────────────────────────────────────────────────
def _own(pid):
    p = get_portfolio_by_id(pid)
    if p and p['user_id'] == session.get('user_id'): return p
    return None


# ── Create ───────────────────────────────────────────────────
@portfolio_bp.route('/portfolio/create', methods=['GET','POST'])
@login_required
def create():
    if request.method == 'POST':
        title = request.form.get('title','').strip()
        if not title:
            flash('Portfolio title is required.', 'danger')
            return render_template('create_portfolio.html')
        pid = create_portfolio(session['user_id'], title)
        flash('Portfolio created!', 'success')
        return redirect(url_for('portfolio.edit_info', portfolio_id=pid))
    return render_template('create_portfolio.html')


# ── Edit Portfolio Info ──────────────────────────────────────
@portfolio_bp.route('/portfolio/<int:portfolio_id>/info', methods=['GET','POST'])
@login_required
def edit_info(portfolio_id):
    portfolio = _own(portfolio_id)
    if not portfolio:
        flash('Portfolio not found.', 'danger')
        return redirect(url_for('portfolio.my_portfolios'))

    if request.method == 'POST':
        # Profile photo upload
        photo_path = portfolio.get('profile_photo')
        if 'profile_photo' in request.files and request.files['profile_photo'].filename:
            new_path = save_upload(request.files['profile_photo'], 'profiles')
            if new_path:
                if photo_path: delete_file(photo_path)
                photo_path = new_path
            else:
                flash('Invalid photo file.', 'warning')

        data = {
            'display_name':   request.form.get('display_name','').strip(),
            'tagline':        request.form.get('tagline','').strip(),
            'bio':            request.form.get('bio','').strip(),
            'location':       request.form.get('location','').strip(),
            'availability':   request.form.get('availability','available'),
            'contact_email':  request.form.get('contact_email','').strip(),
            'github_url':     request.form.get('github_url','').strip(),
            'linkedin_url':   request.form.get('linkedin_url','').strip(),
            'twitter_url':    request.form.get('twitter_url','').strip(),
            'website_url':    request.form.get('website_url','').strip(),
            'tech_stack':     request.form.get('tech_stack','').strip(),
            'years_exp':      request.form.get('years_exp','').strip(),
            'projects_count': request.form.get('projects_count','').strip(),
            'quote':          request.form.get('quote','').strip(),
            'profile_photo':  photo_path,
        }
        update_portfolio(portfolio_id, data)
        flash('Portfolio info saved!', 'success')
        action = request.form.get('action','save')
        if action == 'next':
            return redirect(url_for('portfolio.manage_projects', portfolio_id=portfolio_id))
    
    completion = calculate_completion(portfolio)
    return render_template('edit_info.html', portfolio=portfolio, completion=completion)


# ── Manage Projects ──────────────────────────────────────────
@portfolio_bp.route('/portfolio/<int:portfolio_id>/projects', methods=['GET','POST'])
@login_required
def manage_projects(portfolio_id):
    portfolio = _own(portfolio_id)
    if not portfolio:
        flash('Portfolio not found.', 'danger')
        return redirect(url_for('portfolio.my_portfolios'))

    if request.method == 'POST':
        # Add new project
        data = {
            'title':       request.form.get('title','').strip(),
            'description': request.form.get('description','').strip(),
            'tech_tags':   request.form.get('tech_tags','').strip(),
            'live_url':    request.form.get('live_url','').strip(),
            'github_url':  request.form.get('github_url','').strip(),
            'year':        request.form.get('year','').strip(),
            'is_featured': 1 if request.form.get('is_featured') else 0,
            'sort_order':  int(request.form.get('sort_order', 0) or 0),
        }
        if not data['title']:
            flash('Project title is required.', 'danger')
        else:
            proj_id = create_project(portfolio_id, data)
            # Handle multiple image uploads
            images = request.files.getlist('project_images')
            for i, img in enumerate(images):
                if img and img.filename:
                    path = save_upload(img, 'projects')
                    if path:
                        add_project_image(proj_id, path, is_primary=(i==0), sort_order=i)
            flash('Project added!', 'success')

    projects = get_projects_by_portfolio(portfolio_id)
    # Attach primary image to each project
    for proj in projects:
        proj['primary_image'] = get_primary_image(proj['id'])
        proj['all_images']    = get_images_by_project(proj['id'])

    return render_template('manage_projects.html',
                           portfolio=portfolio, projects=projects)


# ── Edit Single Project ──────────────────────────────────────
@portfolio_bp.route('/portfolio/<int:portfolio_id>/projects/<int:proj_id>/edit',
                    methods=['GET','POST'])
@login_required
def edit_project(portfolio_id, proj_id):
    portfolio = _own(portfolio_id)
    if not portfolio:
        flash('Portfolio not found.', 'danger')
        return redirect(url_for('portfolio.my_portfolios'))
    project = get_project_by_id(proj_id)
    if not project or project['portfolio_id'] != portfolio_id:
        flash('Project not found.', 'danger')
        return redirect(url_for('portfolio.manage_projects', portfolio_id=portfolio_id))

    if request.method == 'POST':
        data = {
            'title':       request.form.get('title','').strip(),
            'description': request.form.get('description','').strip(),
            'tech_tags':   request.form.get('tech_tags','').strip(),
            'live_url':    request.form.get('live_url','').strip(),
            'github_url':  request.form.get('github_url','').strip(),
            'year':        request.form.get('year','').strip(),
            'is_featured': 1 if request.form.get('is_featured') else 0,
            'sort_order':  int(request.form.get('sort_order', project['sort_order']) or 0),
        }
        update_project(proj_id, data)
        # New images
        images = request.files.getlist('project_images')
        existing_count = len(get_images_by_project(proj_id))
        for i, img in enumerate(images):
            if img and img.filename:
                path = save_upload(img, 'projects')
                if path:
                    add_project_image(proj_id, path,
                                      is_primary=(existing_count == 0 and i == 0),
                                      sort_order=existing_count+i)
        flash('Project updated!', 'success')
        return redirect(url_for('portfolio.manage_projects', portfolio_id=portfolio_id))

    images = get_images_by_project(proj_id)
    return render_template('edit_project.html',
                           portfolio=portfolio, project=project, images=images)


# ── Delete Project ───────────────────────────────────────────
@portfolio_bp.route('/portfolio/<int:portfolio_id>/projects/<int:proj_id>/delete',
                    methods=['POST'])
@login_required
def delete_proj(portfolio_id, proj_id):
    portfolio = _own(portfolio_id)
    if portfolio:
        from models.portfolio_model import get_images_by_project
        for img in get_images_by_project(proj_id):
            delete_file(img['image_path'])
        delete_project(proj_id, portfolio_id)
        flash('Project deleted.', 'success')
    return redirect(url_for('portfolio.manage_projects', portfolio_id=portfolio_id))


# ── Delete Project Image ─────────────────────────────────────
@portfolio_bp.route('/portfolio/<int:portfolio_id>/projects/<int:proj_id>/images/<int:img_id>/delete',
                    methods=['POST'])
@login_required
def delete_img(portfolio_id, proj_id, img_id):
    portfolio = _own(portfolio_id)
    if portfolio:
        from models.portfolio_model import get_images_by_project
        for img in get_images_by_project(proj_id):
            if img['id'] == img_id:
                delete_file(img['image_path'])
                delete_project_image(img_id, proj_id)
                break
        flash('Image removed.', 'success')
    return redirect(url_for('portfolio.edit_project',
                            portfolio_id=portfolio_id, proj_id=proj_id))


# ── Template & Preview ───────────────────────────────────────
@portfolio_bp.route('/portfolio/<int:portfolio_id>/template', methods=['GET','POST'])
@login_required
def choose_template(portfolio_id):
    portfolio = _own(portfolio_id)
    if not portfolio:
        flash('Portfolio not found.', 'danger')
        return redirect(url_for('portfolio.my_portfolios'))
    templates = get_all_templates()
    if request.method == 'POST':
        tid = request.form.get('template_id', type=int)
        if tid:
            update_portfolio(portfolio_id, {'template_id': tid})
            flash('Template selected!', 'success')
            return redirect(url_for('portfolio.preview', portfolio_id=portfolio_id))
        flash('Please select a template.', 'danger')
    return render_template('template_selection.html',
                           portfolio=portfolio, templates=templates)


@portfolio_bp.route('/portfolio/<int:portfolio_id>/preview')
@login_required
def preview(portfolio_id):
    portfolio = _own(portfolio_id)
    if not portfolio:
        flash('Portfolio not found.', 'danger')
        return redirect(url_for('portfolio.my_portfolios'))
    projects = get_projects_by_portfolio(portfolio_id)
    for proj in projects:
        proj['all_images']    = get_images_by_project(proj['id'])
        proj['primary_image'] = proj['all_images'][0] if proj['all_images'] else None
    project_images_map = {p['id']: p['all_images'] for p in projects}
    template  = get_template_by_id(portfolio['template_id']) or {'template_file':'template1.html'}
    user      = get_user_by_id(session['user_id'])
    templates = get_all_templates()
    completion = calculate_completion(portfolio)
    return render_template('preview_portfolio.html',
                           portfolio=portfolio, projects=projects,
                           project_images_map=project_images_map,
                           template=template, templates=templates,
                           user=user, completion=completion)


# ── Switch template via AJAX ─────────────────────────────────
@portfolio_bp.route('/portfolio/<int:portfolio_id>/switch-template', methods=['POST'])
@login_required
def switch_template(portfolio_id):
    portfolio = _own(portfolio_id)
    if not portfolio: return jsonify({'status':'error'}), 404
    data = request.get_json() or {}
    if 'template_id' in data:
        update_portfolio(portfolio_id, {'template_id': data['template_id']})
    return jsonify({'status':'ok'})


# ── Render template for iframe ───────────────────────────────
@portfolio_bp.route('/portfolio/<int:portfolio_id>/render')
@login_required
def render_view(portfolio_id):
    portfolio = _own(portfolio_id)
    if not portfolio: return 'Not found', 404
    projects = get_projects_by_portfolio(portfolio_id)
    for proj in projects:
        proj['all_images']    = get_images_by_project(proj['id'])
        proj['primary_image'] = proj['all_images'][0] if proj['all_images'] else None
    project_images_map = {p['id']: p['all_images'] for p in projects}
    template = get_template_by_id(portfolio['template_id']) or {'template_file':'template1.html'}
    user     = get_user_by_id(session['user_id'])
    return render_template(
        f"portfolio_templates/{template['template_file']}",
        portfolio=portfolio, projects=projects,
        project_images_map=project_images_map,
        user=user, standalone=False
    )


# ── Generate / Finalize ──────────────────────────────────────
@portfolio_bp.route('/portfolio/<int:portfolio_id>/generate', methods=['POST'])
@login_required
def generate(portfolio_id):
    portfolio = _own(portfolio_id)
    if not portfolio:
        flash('Portfolio not found.', 'danger')
        return redirect(url_for('portfolio.my_portfolios'))
    update_portfolio(portfolio_id, {'is_finalized': 1})
    flash('Portfolio finalized!', 'success')
    return redirect(url_for('portfolio.preview', portfolio_id=portfolio_id))


# ── Download as ZIP ──────────────────────────────────────────
@portfolio_bp.route('/portfolio/<int:portfolio_id>/download')
@login_required
def download_zip(portfolio_id):
    portfolio = _own(portfolio_id)
    if not portfolio:
        flash('Portfolio not found.', 'danger')
        return redirect(url_for('portfolio.my_portfolios'))

    projects = get_projects_by_portfolio(portfolio_id)
    project_images_map = {}
    for proj in projects:
        imgs = get_images_by_project(proj['id'])
        proj['all_images']    = imgs
        proj['primary_image'] = imgs[0] if imgs else None
        project_images_map[proj['id']] = imgs

    template = get_template_by_id(portfolio['template_id']) or {'template_file':'template1.html'}
    user     = get_user_by_id(session['user_id'])

    zip_buffer = generate_portfolio_zip(
        portfolio=portfolio,
        projects=projects,
        project_images_map=project_images_map,
        user=user,
        template_file=template['template_file']
    )

    safe_name = (portfolio.get('display_name') or portfolio['title']).replace(' ','_').lower()
    return send_file(
        zip_buffer,
        mimetype='application/zip',
        as_attachment=True,
        download_name=f"{safe_name}_portfolio.zip"
    )


# ── My Portfolios ────────────────────────────────────────────
@portfolio_bp.route('/portfolios')
@login_required
def my_portfolios():
    portfolios = get_portfolios_by_user(session['user_id'])
    for p in portfolios:
        p['completion'] = calculate_completion(p)
        p['project_count'] = len(get_projects_by_portfolio(p['id']))
    return render_template('my_portfolios.html', portfolios=portfolios)


# ── Delete Portfolio ─────────────────────────────────────────
@portfolio_bp.route('/portfolio/<int:portfolio_id>/delete', methods=['POST'])
@login_required
def delete(portfolio_id):
    portfolio = _own(portfolio_id)
    if portfolio:
        # Delete all project images from disk
        for img in get_all_images_for_portfolio(portfolio_id):
            delete_file(img['image_path'])
        if portfolio.get('profile_photo'):
            delete_file(portfolio['profile_photo'])
        delete_portfolio(portfolio_id, session['user_id'])
        flash('Portfolio deleted.', 'success')
    return redirect(url_for('portfolio.my_portfolios'))


# ── Duplicate Portfolio ──────────────────────────────────────
@portfolio_bp.route('/portfolio/<int:portfolio_id>/duplicate', methods=['POST'])
@login_required
def duplicate(portfolio_id):
    portfolio = _own(portfolio_id)
    if not portfolio:
        flash('Portfolio not found.', 'danger')
        return redirect(url_for('portfolio.my_portfolios'))
    new_id = duplicate_portfolio(portfolio_id, session['user_id'])
    if new_id:
        flash('Portfolio duplicated!', 'success')
        return redirect(url_for('portfolio.edit_info', portfolio_id=new_id))
    flash('Could not duplicate.', 'danger')
    return redirect(url_for('portfolio.my_portfolios'))
