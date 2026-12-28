from flask import Flask, render_template, request, redirect, url_for, session, flash
from database import get_db
from modules import modules, ensure_extra_schema
from question_bank import build_all, SOURCES
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import mysql.connector
import os

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET_KEY', 'change-this-to-a-long-random-secret')
app.register_blueprint(modules)
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024


@app.errorhandler(413)
def file_too_large(error):
    flash('Upload is too large. Maximum resume size is 2 MB.')
    return redirect(url_for('modules.resources'))

# Create only the additional tables/columns for the new modules.
# Existing student/company/application records are preserved.
try:
    ensure_extra_schema()
    # Placora's original practice bank is seeded once; existing student data is untouched.
    _db = get_db(); _cur = _db.cursor()
    _cur.execute("""CREATE TABLE IF NOT EXISTS placora_questions (id INT AUTO_INCREMENT PRIMARY KEY, sector VARCHAR(20) NOT NULL, set_no INT NOT NULL, category VARCHAR(80), question TEXT NOT NULL, option_a VARCHAR(255), option_b VARCHAR(255), option_c VARCHAR(255), option_d VARCHAR(255), correct_option CHAR(1), explanation TEXT, difficulty VARCHAR(20) DEFAULT 'Medium', INDEX idx_sector_set (sector,set_no)) ENGINE=InnoDB""")
    _cur.execute('SELECT COUNT(*) FROM placora_questions'); _count = _cur.fetchone()[0]
    if _count == 0:
        _bank = build_all()
        for _sector, _items in _bank.items():
            for _set_no, _q in _items:
                _cur.execute('INSERT INTO placora_questions (sector,set_no,category,question,option_a,option_b,option_c,option_d,correct_option,explanation,difficulty) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)', (_sector,_set_no,_q['category'],_q['question'],_q['option_a'],_q['option_b'],_q['option_c'],_q['option_d'],_q['correct_option'],_q['explanation'],_q['difficulty']))
        _db.commit()
    _cur.close(); _db.close()
except Exception as schema_error:
    print('Extra module database setup skipped:', schema_error)

def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if "student_id" not in session:
            return redirect(url_for("login"))
        return function(*args, **kwargs)
    return wrapper


@app.route("/")
def home():
    return render_template("index.html")


# STUDENT REGISTRATION
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        usn = request.form["usn"]
        branch = request.form["branch"]
        email = request.form["email"]
        password = request.form["password"]

        if len(password) < 8:
            flash("Password must contain at least 8 characters.")
            return redirect(url_for("register"))

        db = get_db()
        cursor = db.cursor()

        try:
            password_hash = generate_password_hash(password)

            cursor.execute("""
                INSERT INTO students
                (name, usn, branch, email, password_hash)
                VALUES (%s, %s, %s, %s, %s)
            """, (name, usn, branch, email, password_hash))

            db.commit()
            flash("Registration successful. Please login.")

            return redirect(url_for("login"))

        except mysql.connector.IntegrityError:
            db.rollback()
            flash("USN or email already registered.")
        finally:
            cursor.close()
            db.close()

    return render_template("register.html")


# STUDENT LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        db = get_db()
        cursor = db.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM students WHERE email=%s", (email,)
        )
        student = cursor.fetchone()

        cursor.close()
        db.close()

        if student and check_password_hash(
            student["password_hash"], password
        ):
            session.clear()
            session["student_id"] = student["id"]
            session["student_name"] = student["name"]

            return redirect(url_for("dashboard"))

        flash("Invalid email or password.")

    return render_template("login.html")


# LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


# DASHBOARD
@app.route("/dashboard")
@login_required
def dashboard():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    sid = session["student_id"]

    cursor.execute(
        "SELECT * FROM students WHERE id=%s", (sid,)
    )
    student = cursor.fetchone()

    cursor.execute(
        "SELECT COUNT(*) AS total FROM companies WHERE deadline IS NULL OR deadline >= CURDATE()"
    )
    companies = cursor.fetchone()["total"]

    cursor.execute(
        "SELECT COUNT(*) AS total FROM applications WHERE student_id=%s",
        (sid,)
    )
    applications = cursor.fetchone()["total"]

    cursor.execute(
        "SELECT COUNT(*) AS total FROM test_results WHERE student_id=%s",
        (sid,)
    )
    tests = cursor.fetchone()["total"]

    cursor.execute("""
        SELECT * FROM test_results
        WHERE student_id=%s ORDER BY test_date DESC LIMIT 5
    """, (sid,))
    results = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template(
        "dashboard.html",
        student=student,
        companies=companies,
        applications=applications,
        tests=tests,
        results=results
    )


# STUDENT PROFILE

@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():

    db = get_db()
    cursor = db.cursor(dictionary=True)

    sid = session["student_id"]

    if request.method == "POST":

        name = request.form["name"]
        branch = request.form["branch"]
        cgpa_input = request.form.get("cgpa", "").strip()
        skills = request.form.get("skills", "").strip()

        # Validate CGPA
        try:
            cgpa = float(cgpa_input) if cgpa_input else None

            if cgpa is not None and not 0 <= cgpa <= 10:
                flash("CGPA must be between 0 and 10.")
                return redirect(url_for("profile"))

        except ValueError:
            flash("Please enter a valid CGPA.")
            return redirect(url_for("profile"))

        cursor.execute("""
            UPDATE students
            SET name=%s, branch=%s, cgpa=%s, skills=%s
            WHERE id=%s
        """, (name, branch, cgpa, skills, sid))

        db.commit()

        session["student_name"] = name

        flash("Profile updated successfully.")

    cursor.execute(
        "SELECT * FROM students WHERE id=%s",
        (sid,)
    )

    student = cursor.fetchone()

    cursor.close()
    db.close()

    return render_template("profile.html", student=student)


# PLACEMENT PREPARATION - PLACORA
@app.route("/preparation")
@login_required
def preparation():
    sectors = [
        {"key":"mock", "name":"Mock Test", "desc":"Timed placement simulations", "icon":"⏱", "sources":SOURCES['mock']},
        {"key":"technical", "name":"Technical Practice", "desc":"Core CS, programming, DBMS, OS and networks", "icon":"💻", "sources":SOURCES['technical']},
        {"key":"aptitude", "name":"Aptitude Practice", "desc":"Quantitative, reasoning and numerical ability", "icon":"🧠", "sources":SOURCES['aptitude']},
        {"key":"interview", "name":"Interview Preparation", "desc":"HR, behavioural and technical interview prompts", "icon":"🎤", "sources":SOURCES['interview']},
        {"key":"coding", "name":"Coding Practice", "desc":"Algorithms, data structures and coding concepts", "icon":"⌨️", "sources":SOURCES['coding']}
    ]
    return render_template('preparation.html', sectors=sectors)

@app.route('/practice/<mode>')
@login_required
def practice_landing(mode):
    if mode not in ('aptitude','technical','coding','interview'):
        return redirect(url_for('preparation'))
    return redirect(url_for('practice_set', mode=mode, set_no=1))

@app.route('/practice/<mode>/<int:set_no>')
@login_required
def practice_set(mode, set_no):
    if mode not in ('aptitude','technical','coding','interview') or not 1 <= set_no <= 10:
        return redirect(url_for('preparation'))
    conn=get_db(); cur=conn.cursor(dictionary=True)
    cur.execute('SELECT * FROM placora_questions WHERE sector=%s AND set_no=%s ORDER BY id', (mode,set_no))
    questions=cur.fetchall(); cur.close(); conn.close()
    return render_template('practice.html', questions=questions, mode=mode, set_no=set_no, sources=SOURCES[mode])

@app.route('/mock-test')
@login_required
def mock_test_landing():
    return redirect(url_for('mock_test_set', set_no=1))

@app.route('/mock-test/<int:set_no>', methods=['GET','POST'])
@login_required
def mock_test_set(set_no):
    if not 1 <= set_no <= 10: return redirect(url_for('preparation'))
    if request.method == 'GET':
        conn=get_db(); cur=conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM placora_questions WHERE sector='mock' AND set_no=%s ORDER BY id", (set_no,))
        questions=cur.fetchall(); cur.close(); conn.close()
        if len(questions) != 25:
            flash('This mock test set is not ready. Please contact the administrator.')
            return redirect(url_for('preparation'))
        session['placora_mock_ids']=[q['id'] for q in questions]
        session['placora_mock_started']=__import__('time').time()
        session['placora_mock_set']=set_no
        return render_template('mock_test.html', questions=questions, set_no=set_no, duration=1800)
    ids=session.get('placora_mock_ids', [])
    started=session.get('placora_mock_started')
    if not ids or not started:
        flash('Please start a new mock test.')
        return redirect(url_for('mock_test_set', set_no=set_no))
    expired=(__import__('time').time()-float(started)) > 1800
    conn=get_db(); cur=conn.cursor(dictionary=True)
    marks=','.join(['%s']*len(ids))
    cur.execute(f'SELECT * FROM placora_questions WHERE id IN ({marks})', tuple(ids))
    questions=cur.fetchall(); cur.close(); conn.close()
    answers={q['id']:request.form.get(f"q_{q['id']}") for q in questions}
    score=sum(1 for q in questions if answers.get(q['id'])==q['correct_option'])
    total=len(questions)
    session.pop('placora_mock_ids',None); session.pop('placora_mock_started',None); session.pop('placora_mock_set',None)
    return render_template('mock_result.html', questions=questions, answers=answers, score=score, total=total, expired=expired)

@app.route('/interview')
@login_required
def interview():
    return redirect(url_for('practice_set', mode='interview', set_no=1))

# TEST RESULTS
@app.route("/results")
@login_required
def results():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT * FROM test_results
        WHERE student_id=%s ORDER BY test_date DESC
    """, (session["student_id"],))

    results = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("results.html", results=results)


# COMPANY LIST
@app.route("/companies")
@login_required
def companies():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM companies WHERE deadline IS NULL OR deadline >= CURDATE() ORDER BY id DESC")
    companies = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("companies.html", companies=companies)


# APPLY FOR COMPANY
@app.route("/apply/<int:company_id>", methods=["GET", "POST"])
@login_required
def apply(company_id):
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute(
    "SELECT * FROM companies WHERE id=%s AND (deadline IS NULL OR deadline >= CURDATE())", (company_id,)
    )
    company = cursor.fetchone()

    if not company:
        cursor.close()
        db.close()
        flash("This drive is closed or does not exist.")
        return redirect(url_for("companies"))

    if request.method == "POST":
        # Automatic eligibility check using profile CGPA and allowed branches.
        cursor.execute("SELECT cgpa, branch FROM students WHERE id=%s", (session["student_id"],))
        student_profile = cursor.fetchone()
        minimum = company.get('min_cgpa')
        branches = (company.get('allowed_branches') or '').strip()
        allowed = [b.strip().lower() for b in branches.split(',') if b.strip()]
        if minimum is not None and (student_profile.get('cgpa') is None or float(student_profile['cgpa']) < float(minimum)):
            cursor.close(); db.close(); flash(f"Not eligible: minimum CGPA required is {minimum}. Update your profile if needed.")
            return redirect(url_for('companies'))
        if allowed and (student_profile.get('branch') or '').strip().lower() not in allowed:
            cursor.close(); db.close(); flash('Not eligible: your branch is not included in this drive.')
            return redirect(url_for('companies'))
        try:
            cursor.execute("""
                INSERT INTO applications (student_id, company_id)
                VALUES (%s, %s)
            """, (session["student_id"], company_id))

            db.commit()
            flash("Application submitted successfully.")

        except mysql.connector.IntegrityError:
            db.rollback()
            flash("You have already applied to this company.")

        finally:
            cursor.close()
            db.close()

        return redirect(url_for("applications"))

    cursor.close()
    db.close()

    return render_template("apply.html", company=company)


# APPLICATION TRACKING
@app.route("/applications")
@login_required
def applications():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT c.company_name, c.job_role, c.package,
               a.status, a.applied_at
        FROM applications a
        JOIN companies c ON a.company_id = c.id
        WHERE a.student_id=%s
        ORDER BY a.applied_at DESC
    """, (session["student_id"],))

    applications = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template(
        "applications.html", applications=applications
    )


if __name__ == "__main__":
    app.run(debug=True)