from flask import Flask, render_template, request, redirect, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "secret123"

# ---------------- DATABASE ----------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database.db")

def get_db():
    return sqlite3.connect(DB_PATH)

# ---------------- CREATE TABLES ----------------
def create_tables():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT,
        password TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS feedback(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        message TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS results(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        url TEXT,
        result TEXT
    )
    """)

    conn.commit()
    conn.close()

create_tables()

# ---------------- AI DETECTION ----------------
def check_phishing(url):

    suspicious = ['login', 'verify', 'bank', 'secure']

    score = 0

    if "https" not in url:
        score += 1

    if len(url) > 25:
        score += 1

    for word in suspicious:
        if word in url:
            score += 1

    if score >= 2:
        return "Phishing Website ⚠️"
    else:
        return "Legitimate Website ✅"

# ---------------- HOME ----------------
@app.route('/')
def home():
    return render_template("index.html")

# ---------------- REGISTER ----------------
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        conn = get_db()
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO users(name,email,password) VALUES (?,?,?)",
            (name, email, password)
        )

        conn.commit()
        conn.close()

        return redirect('/login')

    return render_template("register.html")

# ---------------- LOGIN ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        conn = get_db()
        cur = conn.cursor()

        cur.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email, password)
        )

        user = cur.fetchone()

        conn.close()

        if user:
            session['user'] = email
            return redirect('/dashboard')

        else:
            return "Invalid Login"

    return render_template("login.html")

# ---------------- DASHBOARD ----------------
@app.route('/dashboard')
def dashboard():

    if 'user' not in session:
        return redirect('/login')

    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM users")
    users = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM results")
    total = cur.fetchone()[0]

    conn.close()

    return render_template(
        "dashboard.html",
        users=users,
        total=total
    )

# ---------------- CHECK URL ----------------
@app.route('/check', methods=['GET', 'POST'])
def check():

    if request.method == 'POST':

        url = request.form['url']

        result = check_phishing(url)

        conn = get_db()
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO results(url,result) VALUES (?,?)",
            (url, result)
        )

        conn.commit()
        conn.close()

        return render_template(
            "result.html",
            url=url,
            result=result
        )

    return render_template("check_url.html")

# ---------------- WEBSITES ----------------
@app.route('/websites')
def websites():

    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT * FROM results")
    data = cur.fetchall()

    conn.close()

    return render_template("websites.html", data=data)

# ---------------- ADMIN DASHBOARD ----------------
@app.route('/admin_dashboard')
def admin_dashboard():

    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT * FROM users")
    users = cur.fetchall()

    cur.execute("SELECT * FROM feedback")
    feedbacks = cur.fetchall()

    conn.close()

    return render_template(
        "admin_dashboard.html",
        users=users,
        feedbacks=feedbacks
    )

# ---------------- FEEDBACK ----------------
@app.route('/feedback', methods=['GET', 'POST'])
def feedback():

    if request.method == 'POST':

        message = request.form['message']

        conn = get_db()
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO feedback(message) VALUES (?)",
            (message,)
        )

        conn.commit()
        conn.close()

        return redirect('/dashboard')

    return render_template("feedback.html")

# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():

    session.pop('user', None)

    return redirect('/')

# ---------------- RUN ----------------
if __name__ == '__main__':
    app.run(debug=True, use_reloader=False)