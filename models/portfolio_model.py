# models/portfolio_model.py — Portfolio CRUD
from models.db import mysql


# ── Portfolio ───────────────────────────────────────────────

def create_portfolio(user_id, title, template_id=1):
    cur = mysql.connection.cursor()
    cur.execute("INSERT INTO portfolios (user_id,title,template_id) VALUES (%s,%s,%s)",
                (user_id, title, template_id))
    mysql.connection.commit()
    pid = cur.lastrowid; cur.close(); return pid

def get_portfolio_by_id(pid):
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM portfolios WHERE id=%s", (pid,))
    p = cur.fetchone(); cur.close(); return p

def get_portfolios_by_user(user_id):
    cur = mysql.connection.cursor()
    cur.execute("""SELECT p.*, t.template_name
                   FROM portfolios p
                   LEFT JOIN templates t ON p.template_id=t.id
                   WHERE p.user_id=%s ORDER BY p.updated_at DESC""", (user_id,))
    rows = cur.fetchall(); cur.close(); return rows

def update_portfolio(pid, data):
    allowed = ['title','template_id','display_name','tagline','bio','location',
               'availability','profile_photo','contact_email','github_url',
               'linkedin_url','twitter_url','website_url','tech_stack',
               'years_exp','projects_count','quote','is_finalized']
    sets, vals = [], []
    for f in allowed:
        if f in data:
            sets.append(f"{f}=%s"); vals.append(data[f])
    if not sets: return False
    vals.append(pid)
    cur = mysql.connection.cursor()
    cur.execute(f"UPDATE portfolios SET {','.join(sets)} WHERE id=%s", vals)
    mysql.connection.commit(); cur.close(); return True

def delete_portfolio(pid, user_id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM portfolios WHERE id=%s AND user_id=%s", (pid, user_id))
    mysql.connection.commit(); n = cur.rowcount; cur.close(); return n > 0

def duplicate_portfolio(pid, user_id):
    orig = get_portfolio_by_id(pid)
    if not orig or orig['user_id'] != user_id: return None
    cur = mysql.connection.cursor()
    cur.execute("""INSERT INTO portfolios
        (user_id,title,template_id,display_name,tagline,bio,location,availability,
         profile_photo,contact_email,github_url,linkedin_url,twitter_url,website_url,
         tech_stack,years_exp,projects_count,quote)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
        (user_id, orig['title']+' (Copy)', orig['template_id'],
         orig['display_name'], orig['tagline'], orig['bio'], orig['location'],
         orig['availability'], orig['profile_photo'], orig['contact_email'],
         orig['github_url'], orig['linkedin_url'], orig['twitter_url'],
         orig['website_url'], orig['tech_stack'], orig['years_exp'],
         orig['projects_count'], orig['quote']))
    mysql.connection.commit()
    new_pid = cur.lastrowid; cur.close()

    # Duplicate projects (without images to keep it simple)
    projects = get_projects_by_portfolio(pid)
    for proj in projects:
        new_proj_id = create_project(new_pid, {
            'title': proj['title'], 'description': proj['description'],
            'tech_tags': proj['tech_tags'], 'live_url': proj['live_url'],
            'github_url': proj['github_url'], 'year': proj['year'],
            'is_featured': proj['is_featured'], 'sort_order': proj['sort_order']
        })
    return new_pid

def calculate_completion(portfolio):
    fields = ['display_name','tagline','bio','profile_photo','contact_email',
              'github_url','tech_stack']
    filled = sum(1 for f in fields if portfolio.get(f))
    return int((filled / len(fields)) * 100)


# ── Projects ────────────────────────────────────────────────

def create_project(portfolio_id, data):
    cur = mysql.connection.cursor()
    cur.execute("""INSERT INTO projects
        (portfolio_id,title,description,tech_tags,live_url,github_url,year,is_featured,sort_order)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
        (portfolio_id, data.get('title',''), data.get('description',''),
         data.get('tech_tags',''), data.get('live_url',''), data.get('github_url',''),
         data.get('year',''), data.get('is_featured',0), data.get('sort_order',0)))
    mysql.connection.commit()
    proj_id = cur.lastrowid; cur.close(); return proj_id

def get_projects_by_portfolio(portfolio_id):
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM projects WHERE portfolio_id=%s ORDER BY sort_order,id", (portfolio_id,))
    rows = cur.fetchall(); cur.close(); return rows

def get_project_by_id(proj_id):
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM projects WHERE id=%s", (proj_id,))
    p = cur.fetchone(); cur.close(); return p

def update_project(proj_id, data):
    allowed = ['title','description','tech_tags','live_url','github_url',
               'year','is_featured','sort_order']
    sets, vals = [], []
    for f in allowed:
        if f in data:
            sets.append(f"{f}=%s"); vals.append(data[f])
    if not sets: return False
    vals.append(proj_id)
    cur = mysql.connection.cursor()
    cur.execute(f"UPDATE projects SET {','.join(sets)} WHERE id=%s", vals)
    mysql.connection.commit(); cur.close(); return True

def delete_project(proj_id, portfolio_id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM projects WHERE id=%s AND portfolio_id=%s", (proj_id, portfolio_id))
    mysql.connection.commit(); n = cur.rowcount; cur.close(); return n > 0


# ── Project Images ───────────────────────────────────────────

def add_project_image(project_id, image_path, is_primary=0, sort_order=0):
    cur = mysql.connection.cursor()
    cur.execute("""INSERT INTO project_images (project_id,image_path,is_primary,sort_order)
                   VALUES (%s,%s,%s,%s)""", (project_id, image_path, is_primary, sort_order))
    mysql.connection.commit()
    img_id = cur.lastrowid; cur.close(); return img_id

def get_images_by_project(project_id):
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM project_images WHERE project_id=%s ORDER BY sort_order,id",
                (project_id,))
    rows = cur.fetchall(); cur.close(); return rows

def get_primary_image(project_id):
    cur = mysql.connection.cursor()
    cur.execute("""SELECT * FROM project_images WHERE project_id=%s AND is_primary=1
                   LIMIT 1""", (project_id,))
    img = cur.fetchone()
    if not img:
        cur.execute("SELECT * FROM project_images WHERE project_id=%s LIMIT 1", (project_id,))
        img = cur.fetchone()
    cur.close(); return img

def delete_project_image(img_id, project_id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM project_images WHERE id=%s AND project_id=%s", (img_id, project_id))
    mysql.connection.commit(); cur.close()

def get_all_images_for_portfolio(portfolio_id):
    """Fetch all images for all projects in a portfolio (for ZIP generation)."""
    cur = mysql.connection.cursor()
    cur.execute("""SELECT pi.*, p.portfolio_id
                   FROM project_images pi
                   JOIN projects p ON pi.project_id=p.id
                   WHERE p.portfolio_id=%s""", (portfolio_id,))
    rows = cur.fetchall(); cur.close(); return rows
