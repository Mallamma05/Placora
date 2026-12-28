import os
from datetime import datetime
from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, current_app, send_from_directory
from werkzeug.utils import secure_filename
from werkzeug.security import check_password_hash
from database import get_db

modules = Blueprint('modules', __name__)
ALLOWED_EXTENSIONS = {'pdf'}
MAX_RESUME_SIZE = 2 * 1024 * 1024  # 2 MB (for 500 KB use 500 * 1024)
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads', 'resumes')


def ensure_extra_schema():
    """Create new module tables and add missing columns without deleting data."""
    db = get_db(); cur = db.cursor()
    additions = {
        'students': [('cgpa', 'DECIMAL(4,2) NULL'), ('skills', 'TEXT NULL'), ('resume_filename', 'VARCHAR(255) NULL')],
        'companies': [('min_cgpa', 'DECIMAL(4,2) NULL'), ('allowed_branches', 'VARCHAR(255) NULL'), ('drive_date', 'DATE NULL')],
        'applications': [('current_round', 'VARCHAR(100) DEFAULT \'Applied\''), ('officer_feedback', 'TEXT NULL')]
    }
    try:
        for table, columns in additions.items():
            for column, definition in columns:
                cur.execute("SELECT COUNT(*) AS n FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME=%s AND COLUMN_NAME=%s", (table, column))
                if cur.fetchone()[0] == 0:
                    cur.execute(f"ALTER TABLE `{table}` ADD COLUMN `{column}` {definition}")
        cur.execute("""CREATE TABLE IF NOT EXISTS staff_users (
            id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(100) NOT NULL,
            email VARCHAR(120) NOT NULL UNIQUE, password_hash VARCHAR(255) NOT NULL,
            role ENUM('admin','officer') NOT NULL DEFAULT 'officer', created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB""")
        cur.execute("""CREATE TABLE IF NOT EXISTS student_projects (
            id INT AUTO_INCREMENT PRIMARY KEY, student_id INT NOT NULL, title VARCHAR(150) NOT NULL,
            description TEXT, technologies VARCHAR(255), project_url VARCHAR(500),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE
        ) ENGINE=InnoDB""")
        cur.execute("""CREATE TABLE IF NOT EXISTS student_certificates (
            id INT AUTO_INCREMENT PRIMARY KEY, student_id INT NOT NULL, certificate_name VARCHAR(150) NOT NULL,
            issuer VARCHAR(150), certificate_url VARCHAR(500), issued_on DATE NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE
        ) ENGINE=InnoDB""")
        cur.execute("""CREATE TABLE IF NOT EXISTS placement_notifications (
            id INT AUTO_INCREMENT PRIMARY KEY, student_id INT NULL, title VARCHAR(200) NOT NULL,
            message TEXT NOT NULL, is_read TINYINT(1) NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE
        ) ENGINE=InnoDB""")
        cur.execute("""CREATE TABLE IF NOT EXISTS application_history (
            id INT AUTO_INCREMENT PRIMARY KEY, application_id INT NOT NULL,
            status VARCHAR(60) NOT NULL, round_name VARCHAR(100), feedback TEXT,
            updated_by INT NULL, updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(application_id) REFERENCES applications(id) ON DELETE CASCADE
        ) ENGINE=InnoDB""")
        db.commit()
    finally:
        cur.close(); db.close()


def staff_required(*roles):
    def decorator(fn):
        @wraps(fn)
        def wrapped(*args, **kwargs):
            if not session.get('staff_id'):
                return redirect(url_for('modules.staff_login'))
            if roles and session.get('staff_role') not in roles:
                flash('You do not have permission to access that page.')
                return redirect(url_for('modules.staff_dashboard'))
            return fn(*args, **kwargs)
        return wrapped
    return decorator


def is_pdf(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@modules.route('/resources', methods=['GET', 'POST'])
def resources():
    if not session.get('student_id'):
        return redirect(url_for('login'))
    sid = session['student_id']; db=get_db(); cur=db.cursor(dictionary=True)
    if request.method == 'POST':
        action=request.form.get('action')
        if action == 'project':
            title=request.form.get('title','').strip()
            if title:
                cur.execute('INSERT INTO student_projects (student_id,title,description,technologies,project_url) VALUES (%s,%s,%s,%s,%s)', (sid,title,request.form.get('description'),request.form.get('technologies'),request.form.get('project_url')))
                db.commit(); flash('Project added to your profile.')
        elif action == 'certificate':
            name=request.form.get('certificate_name','').strip()
            if name:
                cur.execute('INSERT INTO student_certificates (student_id,certificate_name,issuer,certificate_url,issued_on) VALUES (%s,%s,%s,%s,%s)', (sid,name,request.form.get('issuer'),request.form.get('certificate_url'),request.form.get('issued_on') or None))
                db.commit(); flash('Certificate added to your profile.')
        elif action == 'resume':
            file=request.files.get('resume')
            if not file or not file.filename:
                flash('Choose a PDF resume first.')
            elif file.seek(0, os.SEEK_END) > MAX_RESUME_SIZE:
                flash('Resume is too large. Maximum size is 2 MB.')
            else:
                file.seek(0)  # go back to the start before saving
                os.makedirs(UPLOAD_FOLDER, exist_ok=True)
                filename=f"student_{sid}_{secure_filename(file.filename)}"
                file.save(os.path.join(UPLOAD_FOLDER, filename))
                cur.execute('UPDATE students SET resume_filename=%s WHERE id=%s',(filename,sid)); db.commit()
                flash('Resume uploaded successfully.')
        cur.close(); db.close(); return redirect(url_for('modules.resources'))
    cur.execute('SELECT name,usn,branch,cgpa,skills,resume_filename FROM students WHERE id=%s',(sid,)); student=cur.fetchone()
    cur.execute('SELECT * FROM student_projects WHERE student_id=%s ORDER BY id DESC',(sid,)); projects=cur.fetchall()
    cur.execute('SELECT * FROM student_certificates WHERE student_id=%s ORDER BY id DESC',(sid,)); certificates=cur.fetchall()
    cur.close(); db.close()
    return render_template('resources.html', student=student, projects=projects, certificates=certificates)


@modules.route('/resume/<filename>')
def resume_download(filename):
    if not session.get('student_id'):
        return redirect(url_for('login'))
    db=get_db(); cur=db.cursor(); cur.execute('SELECT resume_filename FROM students WHERE id=%s',(session['student_id'],)); row=cur.fetchone(); cur.close(); db.close()
    if not row or row[0] != filename:
        flash('Resume not found.'); return redirect(url_for('modules.resources'))
    return send_from_directory(UPLOAD_FOLDER, filename, as_attachment=True)


@modules.route('/my-notifications')
def my_notifications():
    if not session.get('student_id'): return redirect(url_for('login'))
    db=get_db(); cur=db.cursor(dictionary=True)
    cur.execute('SELECT * FROM placement_notifications WHERE student_id IS NULL OR student_id=%s ORDER BY created_at DESC',(session['student_id'],)); rows=cur.fetchall()
    cur.execute('UPDATE placement_notifications SET is_read=1 WHERE student_id IS NULL OR student_id=%s',(session['student_id'],)); db.commit(); cur.close(); db.close()
    return render_template('notifications.html', notifications=rows)


@modules.route('/staff-login', methods=['GET','POST'])
def staff_login():
    if request.method=='POST':
        email=request.form.get('email','').strip(); password=request.form.get('password','')
        db=get_db(); cur=db.cursor(dictionary=True); cur.execute('SELECT * FROM staff_users WHERE email=%s',(email,)); staff=cur.fetchone(); cur.close(); db.close()
        if staff and check_password_hash(staff['password_hash'],password):
            session.clear(); session['staff_id']=staff['id']; session['staff_name']=staff['name']; session['staff_role']=staff['role']
            return redirect(url_for('modules.staff_dashboard'))
        flash('Invalid staff login. Ask the administrator to create your account.')
    return render_template('staff_login.html')


@modules.route('/staff-logout')
def staff_logout():
    session.clear(); return redirect(url_for('home'))


@modules.route('/staff')
@staff_required('admin','officer')
def staff_dashboard():
    db=get_db(); cur=db.cursor(dictionary=True)
    cur.execute('SELECT COUNT(*) total FROM students'); students=cur.fetchone()['total']
    cur.execute('SELECT COUNT(*) total FROM companies WHERE deadline IS NULL OR deadline >= CURDATE()'); companies=cur.fetchone()['total']
    cur.execute("SELECT COUNT(*) total FROM applications WHERE status IN ('Selected','Placed')"); selected=cur.fetchone()['total']
    cur.execute('SELECT a.id,a.status,a.current_round,s.name student_name,c.company_name FROM applications a JOIN students s ON s.id=a.student_id JOIN companies c ON c.id=a.company_id ORDER BY a.applied_at DESC LIMIT 15'); applications=cur.fetchall()
    cur.close(); db.close()
    return render_template('staff_dashboard.html',students=students,companies=companies,selected=selected,applications=applications)


@modules.route('/staff/companies', methods=['GET','POST'])
@staff_required('admin','officer')
def manage_companies():
    db=get_db(); cur=db.cursor(dictionary=True)
    if request.method=='POST':
        try:
            min_cgpa=request.form.get('min_cgpa') or None
            cur.execute('INSERT INTO companies (company_name,job_role,package,eligibility,required_skills,deadline,min_cgpa,allowed_branches,drive_date) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)', (request.form['company_name'],request.form.get('job_role'),request.form.get('package'),request.form.get('eligibility'),request.form.get('required_skills'),request.form.get('deadline') or None,min_cgpa,request.form.get('allowed_branches'),request.form.get('drive_date') or None))
            db.commit()
            cur.execute('INSERT INTO placement_notifications (student_id,title,message) VALUES (NULL,%s,%s)',('New placement drive',f"{request.form['company_name']} - {request.form.get('job_role','Role')} is now listed. Check eligibility and deadline.")); db.commit()
            flash('Company drive added and students notified.')
        except Exception as exc:
            db.rollback(); flash(f'Could not add company: {exc}')
        cur.close(); db.close(); return redirect(url_for('modules.manage_companies'))
    cur.execute('SELECT *, (deadline < CURDATE()) AS is_expired FROM companies ORDER BY id DESC'); rows=cur.fetchall(); cur.close(); db.close()
    return render_template('manage_companies.html', companies=rows)

@modules.route('/staff/companies/<int:company_id>/edit', methods=['GET','POST'])
@staff_required('admin','officer')
def edit_company(company_id):
    db=get_db(); cur=db.cursor(dictionary=True)
    cur.execute('SELECT * FROM companies WHERE id=%s',(company_id,)); company=cur.fetchone()
    if not company:
        cur.close(); db.close(); flash('Company drive not found.')
        return redirect(url_for('modules.manage_companies'))
    if request.method=='POST':
        f=request.form
        try:
            cur.execute('UPDATE companies SET company_name=%s,job_role=%s,package=%s,eligibility=%s,required_skills=%s,deadline=%s,min_cgpa=%s,allowed_branches=%s,drive_date=%s WHERE id=%s',
                (f['company_name'],f.get('job_role'),f.get('package'),f.get('eligibility'),f.get('required_skills'),f.get('deadline') or None,f.get('min_cgpa') or None,f.get('allowed_branches'),f.get('drive_date') or None,company_id))
            db.commit(); flash('Company drive updated.')
        except Exception as exc:
            db.rollback(); flash(f'Could not update company: {exc}')
        cur.close(); db.close()
        return redirect(url_for('modules.manage_companies'))
    cur.close(); db.close()
    return render_template('edit_company.html', company=company)

@modules.route('/staff/application/<int:application_id>', methods=['POST'])
@staff_required('admin','officer')
def update_application(application_id):
    status=request.form.get('status'); round_name=request.form.get('round_name','').strip(); feedback=request.form.get('feedback','').strip()
    allowed={'Applied','Shortlisted','Aptitude Test','Technical Round','HR Round','Selected','Rejected'}
    if status not in allowed:
        flash('Invalid application status.'); return redirect(url_for('modules.staff_dashboard'))
    db=get_db(); cur=db.cursor()
    cur.execute('UPDATE applications SET status=%s,current_round=%s,officer_feedback=%s WHERE id=%s',(status,round_name or status,feedback,application_id))
    if cur.rowcount:
        cur.execute('INSERT INTO application_history (application_id,status,round_name,feedback,updated_by) VALUES (%s,%s,%s,%s,%s)',(application_id,status,round_name,feedback,session['staff_id']))
        cur.execute('SELECT student_id FROM applications WHERE id=%s',(application_id,)); student_id=cur.fetchone()[0]
        cur.execute('INSERT INTO placement_notifications (student_id,title,message) VALUES (%s,%s,%s)',(student_id,'Application status updated',f'Your application status is now {status}. {feedback}'))
        db.commit(); flash('Application tracking updated and student notified.')
    else: db.rollback(); flash('Application not found.')
    cur.close(); db.close(); return redirect(url_for('modules.staff_dashboard'))


@modules.route('/staff/notifications', methods=['GET','POST'])
@staff_required('admin','officer')
def send_notification():
    if request.method=='POST':
        db=get_db(); cur=db.cursor(); cur.execute('INSERT INTO placement_notifications (student_id,title,message) VALUES (NULL,%s,%s)',(request.form.get('title'),request.form.get('message'))); db.commit(); cur.close(); db.close(); flash('Notification sent to all students.'); return redirect(url_for('modules.send_notification'))
    return render_template('staff_notification.html')


@modules.route('/staff/reports')
@staff_required('admin','officer')
def reports():
    db=get_db(); cur=db.cursor(dictionary=True)
    cur.execute('SELECT COUNT(*) total FROM students'); total_students=cur.fetchone()['total']
    cur.execute("SELECT COUNT(DISTINCT student_id) total FROM applications WHERE status IN ('Selected','Placed')"); placed=cur.fetchone()['total']
    cur.execute('SELECT c.company_name, COUNT(a.id) applications, SUM(CASE WHEN a.status IN (\'Selected\',\'Placed\') THEN 1 ELSE 0 END) selected FROM companies c LEFT JOIN applications a ON a.company_id=c.id GROUP BY c.id,c.company_name ORDER BY applications DESC'); company_stats=cur.fetchall()
    cur.execute('SELECT branch, COUNT(*) students FROM students GROUP BY branch ORDER BY branch'); branch_stats=cur.fetchall()
    cur.close(); db.close(); percentage=round((placed*100/total_students),2) if total_students else 0
    return render_template('reports.html',total_students=total_students,placed=placed,percentage=percentage,company_stats=company_stats,branch_stats=branch_stats)
