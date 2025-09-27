# app.py — JobLink Lite (full backend; enriched job descriptions; resume upload; OTP; admin view)
from flask import Flask, jsonify, request, g, render_template, send_from_directory
import sqlite3
import os
import secrets
from datetime import datetime, timedelta
from werkzeug.utils import secure_filename

DB_PATH = 'joblink_lite.db'
OTP_TTL_MINUTES = 5
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx'}

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app = Flask(__name__, template_folder='templates', static_folder='static')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ---------- Database helpers ----------
def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        init_db_if_missing()
        db = g._database = sqlite3.connect(DB_PATH, detect_types=sqlite3.PARSE_DECLTYPES)
        db.row_factory = sqlite3.Row
    return db

def init_db_if_missing():
    # create file and seed only if missing (keeps existing DB if present)
    if os.path.exists(DB_PATH):
        return

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.executescript("""
    CREATE TABLE profiles (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      name TEXT,
      title TEXT,
      location TEXT,
      skills TEXT
    );

    CREATE TABLE jobs (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      title TEXT,
      company TEXT,
      location TEXT,
      type TEXT,
      experience INTEGER,
      description TEXT,
      created_at TEXT
    );

    CREATE TABLE applications (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      job_id INTEGER,
      name TEXT,
      email TEXT,
      phone TEXT,
      address TEXT,
      course TEXT,
      year TEXT,
      otp TEXT,
      applied_at TEXT
    );

    CREATE TABLE otps (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      contact TEXT,
      otp TEXT,
      expires_at TEXT,
      created_at TEXT
    );
    """)

    # seed some profiles (small set to make recommend meaningful)
    profiles = [
        ("Asha Kumar","Frontend Engineer","Bengaluru, IN","react,js,css"),
        ("Rahul Verma","Data Scientist","Mumbai, IN","python,ml,sql"),
        ("Sneha Iyer","DevOps Engineer","Pune, IN","docker,kubernetes,ci/cd"),
        ("Arjun Patel","Backend Engineer","Hyderabad, IN","python,flask,sql"),
        ("Meera Joshi","UI/UX Designer","Delhi, IN","figma,ux,ui")
    ]
    cur.executemany("INSERT INTO profiles (name,title,location,skills) VALUES (?,?,?,?)", profiles)

    # seed 32 enriched jobs (each description includes required skills)
    jobs = [
      ("Software Engineer", "TechWorks", "Bengaluru, IN", "FT", 2,
       "Develop full-stack web applications and services. Skills: Python, JavaScript, HTML/CSS, SQL, Git."),
      ("Senior Software Engineer", "TechWorks", "Bengaluru, IN", "FT", 5,
       "Lead backend systems and mentor engineering teams. Skills: Java, Spring Boot, Microservices, Docker, Kubernetes."),
      ("Frontend Developer", "PixelForge", "Remote", "FT", 2,
       "Build responsive, accessible user interfaces. Skills: React.js, JavaScript (ES6+), HTML5, CSS3, Tailwind or Bootstrap."),
      ("Backend Developer", "DataCore", "Hyderabad, IN", "FT", 3,
       "Design and implement scalable APIs and database schemas. Skills: Node.js or Python (Flask/Django), REST, SQL/NoSQL, Docker."),
      ("Mobile (Android) Engineer", "MobileLab", "Pune, IN", "FT", 2,
       "Develop native Android applications. Skills: Kotlin, Android SDK, Jetpack libraries, REST APIs."),
      ("iOS Developer", "MobileLab", "Mumbai, IN", "FT", 3,
       "Build native iOS apps with modern patterns. Skills: Swift, SwiftUI/UIKit, Xcode, Instruments."),
      ("Data Scientist", "DataLab", "Mumbai, IN", "FT", 3,
       "Perform data analysis and modelling for product features. Skills: Python, Pandas, NumPy, Scikit-learn, SQL, statistics."),
      ("Machine Learning Engineer", "AIWorks", "Bengaluru, IN", "FT", 4,
       "Productionize ML models and build data pipelines. Skills: Python, TensorFlow/PyTorch, feature engineering, Docker, cloud ML services."),
      ("DevOps Engineer", "CloudCorp", "Bengaluru, IN", "FT", 2,
       "Automate infrastructure and CI/CD pipelines. Skills: Linux, Docker, Kubernetes, Terraform, Jenkins, AWS/GCP."),
      ("Cloud Architect", "CloudCorp", "Remote", "FT", 6,
       "Design cloud-native architectures and migration strategies. Skills: AWS/Azure/GCP, Kubernetes, networking, security."),
      ("QA Engineer", "AssureSoft", "Chennai, IN", "FT", 2,
       "Write automated tests and own QA pipelines. Skills: Selenium, Cypress, Postman, test automation frameworks."),
      ("Product Manager", "InnovateX", "Delhi, IN", "FT", 4,
       "Drive product vision and coordinate cross-functional teams. Skills: Product strategy, roadmaps, Agile, stakeholder management."),
      ("Project Manager", "InfraBuild", "Bengaluru, IN", "FT", 4,
       "Manage project delivery across teams. Skills: Scrum/Agile, project planning, risk management, communication."),
      ("Business Analyst", "BizSolve", "Mumbai, IN", "FT", 2,
       "Analyze business requirements and produce specs. Skills: SQL, Excel, Tableau/Power BI, process mapping."),
      ("UX / UI Designer", "PixelForge", "Remote", "FT", 2,
       "Design user-centred interfaces and prototypes. Skills: Figma, Adobe XD, prototyping, usability testing."),
      ("Graphic Designer", "CreativeHouse", "Pune, IN", "FT", 2,
       "Create marketing assets and brand creatives. Skills: Photoshop, Illustrator, layout, typography."),
      ("Marketing Manager", "BrandUp", "Mumbai, IN", "FT", 3,
       "Plan and execute growth campaigns. Skills: SEO, SEM, Google Analytics, content marketing."),
      ("Social Media Manager", "BrandUp", "Remote", "FT", 2,
       "Manage online presence and campaigns. Skills: Social strategy, copywriting, scheduling tools, analytics."),
      ("Sales Executive", "SalesPro", "Delhi, IN", "FT", 1,
       "Find leads and close deals for SMB clients. Skills: Communication, CRM (Salesforce), negotiation."),
      ("Account Manager", "SalesPro", "Bengaluru, IN", "FT", 3,
       "Own post-sales relationships and upsells. Skills: Account management, CRM, stakeholder communication."),
      ("Customer Success Manager", "HappyClient", "Remote", "FT", 2,
       "Drive adoption and retention for customers. Skills: Onboarding, customer support, CRM."),
      ("HR / Talent Acquisition", "PeopleFirst", "Mumbai, IN", "FT", 2,
       "Manage hiring and candidate experience. Skills: Sourcing, interviewing, LinkedIn Recruiter."),
      ("Finance Analyst", "FinSight", "Mumbai, IN", "FT", 2,
       "Financial planning and analysis for product teams. Skills: Excel, SQL, financial modelling, Power BI/Tableau."),
      ("Risk Analyst", "RiskGuard", "Bengaluru, IN", "FT", 3,
       "Assess operational and financial risks. Skills: Statistics, SQL, risk frameworks, reporting."),
      ("Compliance Officer", "TrustBank", "Mumbai, IN", "FT", 4,
       "Maintain regulatory compliance and controls. Skills: Banking regs, policy writing, audits."),
      ("Legal Counsel", "LawDesk", "Delhi, IN", "FT", 5,
       "Provide legal advice and contract support. Skills: Contract law, corporate governance, negotiation."),
      ("Operations Manager", "OpsOne", "Bengaluru, IN", "FT", 4,
       "Improve processes and run operations. Skills: Process optimization, Lean, Six Sigma."),
      ("Supply Chain Manager", "LogiChain", "Pune, IN", "FT", 3,
       "Manage procurement and logistics. Skills: SAP, procurement, inventory management."),
      ("Technical Writer", "DocuTech", "Remote", "FT", 2,
       "Write developer docs and API guides. Skills: Markdown, Git, API documentation, clear writing."),
      ("Intern - Frontend", "StartFast", "Remote", "Intern", 0,
       "Assist with frontend tasks. Skills: HTML, CSS, basic JavaScript."),
      ("Intern - Data", "DataSprint", "Bengaluru, IN", "Intern", 0,
       "Support data cleaning & reporting. Skills: Python, Pandas, Excel.")
    ]

    for j in jobs:
        cur.execute(
            "INSERT INTO jobs (title,company,location,type,experience,description,created_at) VALUES (?,?,?,?,?,?,?)",
            (j[0], j[1], j[2], j[3], j[4], j[5], datetime.utcnow().isoformat())
        )

    conn.commit()
    conn.close()

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def rows_to_dicts(cursor, rows):
    cols = [c[0] for c in cursor.description]
    return [dict(zip(cols, r)) for r in rows]

def run_db(query, args=()):
    conn = get_db()
    cur = conn.cursor()
    cur.execute(query, args)
    conn.commit()
    last = cur.lastrowid
    cur.close()
    return last

# ---------- Pages ----------
@app.route('/')
def page_login():
    return render_template('login.html')

@app.route('/categories')
def page_categories():
    return render_template('categories.html')

@app.route('/jobs')
def page_jobs():
    return render_template('jobs.html')

@app.route('/apply')
def page_apply():
    return render_template('apply.html')

@app.route('/dashboard')
def page_dashboard():
    return render_template('dashboard.html')

# ---------- API endpoints ----------
@app.route('/api/jobs', methods=['GET'])
def api_jobs():
    # returns all jobs; front-end filters by category or shows all
    cur = get_db().cursor()
    cur.execute("SELECT id,title,company,location,type,experience,description,created_at FROM jobs ORDER BY created_at DESC")
    rows = cur.fetchall()
    return jsonify(rows_to_dicts(cur, rows))

@app.route('/api/generate_otp', methods=['POST'])
def api_generate_otp():
    try:
        data = request.get_json() or {}
        contact = (data.get('contact') or '').strip()
        print(f"OTP request received for contact: {contact}")
        
        if not contact:
            print("Error: No contact provided")
            return jsonify({'error':'contact required'}), 400
        
        otp = f"{secrets.randbelow(900000)+100000:06d}"
        expires_at = (datetime.utcnow() + timedelta(minutes=OTP_TTL_MINUTES)).isoformat()
        
        print(f"Generated OTP: {otp} for contact: {contact}")
        
        run_db("INSERT INTO otps (contact, otp, expires_at, created_at) VALUES (?,?,?,?)",
               (contact, otp, expires_at, datetime.utcnow().isoformat()))
        
        print("OTP saved to database successfully")
        
        # For demo: return the OTP in the response so you can show it — in production you'd send via SMS/email
        return jsonify({'contact': contact, 'otp': otp, 'expires_at': expires_at}), 201
        
    except Exception as e:
        print(f"Error generating OTP: {e}")
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/api/apply', methods=['POST'])
def api_apply_route():
    data = request.get_json() or {}
    job_id = data.get('job_id')
    name = (data.get('name') or '').strip()
    email = (data.get('email') or '').strip()
    phone = (data.get('phone') or '').strip()
    address = (data.get('address') or '').strip()
    course = (data.get('course') or '').strip()
    year = (data.get('year') or '').strip()
    otp = (data.get('otp') or '').strip()

    if not job_id:
        return jsonify({'error':'job_id required'}), 400
    if not name or not (email or phone) or not course or not year or not otp:
        return jsonify({'error':'missing required fields'}), 400

    contact = email if email else phone
    cur = get_db().cursor()
    cur.execute("SELECT otp, expires_at FROM otps WHERE contact = ? ORDER BY id DESC LIMIT 1", (contact,))
    row = cur.fetchone()
    if not row:
        return jsonify({'error':'No OTP generated for this contact'}), 400
    stored_otp = row[0]
    expires_at = datetime.fromisoformat(row[1])
    if datetime.utcnow() > expires_at:
        return jsonify({'error':'OTP expired'}), 400
    if otp != stored_otp:
        return jsonify({'error':'Invalid OTP'}), 400

    run_db("""INSERT INTO applications (job_id, name, email, phone, address, course, year, otp, applied_at)
              VALUES (?,?,?,?,?,?,?,?,?)""",
           (int(job_id), name, email, phone, address, course, year, otp, datetime.utcnow().isoformat()))
    return jsonify({'ok': True, 'message': 'Application submitted'}), 201

@app.route('/upload_resume', methods=['POST'])
def upload_resume():
    email = request.form.get('email') or ''
    if 'file' not in request.files:
        return jsonify({'error':'No file part'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error':'No selected file'}), 400
    if file and allowed_file(file.filename):
        filename = secure_filename(f"{email}_{file.filename}")
        path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(path)
        return jsonify({'ok': True, 'filename': filename}), 201
    return jsonify({'error':'Invalid file type'}), 400

@app.route('/get_resume/<email>')
def get_resume(email):
    # find first file that starts with email_
    for f in os.listdir(app.config['UPLOAD_FOLDER']):
        if f.startswith(email + "_"):
            return send_from_directory(app.config['UPLOAD_FOLDER'], f, as_attachment=True)
    return jsonify({'error':'Resume not found'}), 404

@app.route('/study_materials')
def study_materials():
    # return JSON list of study resources
    resources = [
        {"title":"Internship Guide: How to start", "link":"https://example.com/intern-guide.pdf"},
        {"title":"Python Basics (official tutorial)", "link":"https://docs.python.org/3/tutorial/"},
        {"title":"Kaggle Learn - Data Science", "link":"https://www.kaggle.com/learn"},
        {"title":"Frontend Roadmap", "link":"https://roadmap.sh/frontend"},
        {"title":"Git & GitHub Basics", "link":"https://docs.github.com/en/get-started/quickstart"}
    ]
    return jsonify(resources)

@app.route('/api/profiles', methods=['GET'])
def api_profiles():
    cur = get_db().cursor()
    cur.execute("SELECT id, name, title, location, skills FROM profiles ORDER BY id")
    return jsonify(rows_to_dicts(cur, cur.fetchall()))

@app.route('/api/recommend/<int:job_id>', methods=['GET'])
def api_recommend(job_id):
    cur = get_db().cursor()
    cur.execute("SELECT title, description FROM jobs WHERE id = ?", (job_id,))
    job = cur.fetchone()
    if not job:
        return jsonify({'candidates': []})
    text = ((job[0] or '') + ' ' + (job[1] or '')).lower()
    cur.execute("SELECT id, name, skills, title FROM profiles")
    candidates = []
    for pid, name, skills, ptitle in cur.fetchall():
        score = 0
        if skills:
            for s in skills.split(','):
                if s.strip().lower() in text:
                    score += 2
        if ptitle and any(w in text for w in ptitle.lower().split()):
            score += 1
        candidates.append({'id': pid, 'name': name, 'score': score})
    candidates.sort(key=lambda x: x['score'], reverse=True)
    return jsonify({'candidates': candidates[:5]})

@app.route('/admin/applications')
def admin_applications():
    cur = get_db().cursor()
    cur.execute("""SELECT a.id, a.job_id, j.title AS job_title, a.name, a.email, a.phone, a.course, a.year, a.applied_at
                   FROM applications a LEFT JOIN jobs j ON j.id = a.job_id ORDER BY a.applied_at DESC""")
    rows = cur.fetchall()
    html = ["<h2>Applications (admin)</h2>", "<table border='1' cellpadding='6' cellspacing='0'>",
            "<tr><th>ID</th><th>Job</th><th>Name</th><th>Email</th><th>Phone</th><th>Course</th><th>Year</th><th>Applied At</th></tr>"]
    for r in rows:
        html.append(f"<tr><td>{r[0]}</td><td>{r[2] or ''}</td><td>{r[3]}</td><td>{r[4] or ''}</td><td>{r[5] or ''}</td><td>{r[6] or ''}</td><td>{r[7] or ''}</td><td>{r[8] or ''}</td></tr>")
    html.append("</table>")
    return "<html><body style='font-family:Inter,Arial;padding:16px'>" + "\n".join(html) + "</body></html>"

# static fallback
@app.route('/static/<path:path>')
def static_files(path):
    return send_from_directory('static', path)

if __name__ == '__main__':
    init_db_if_missing()
    print("Starting CareerLaunch server...")
    print("Local access: http://127.0.0.1:5000")
    print("Local access: http://localhost:5000")
    app.run(debug=True, host='127.0.0.1', port=5000)
