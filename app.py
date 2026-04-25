from flask import Flask, render_template, request, redirect, session
import sqlite3, os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "secret123"
app.config['UPLOAD_FOLDER'] = 'static/uploads'

# ---------------- DATABASE ----------------
def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    # USERS TABLE
    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT,
        profile TEXT
    )
    """)

    # PROJECTS TABLE
    c.execute("""
    CREATE TABLE IF NOT EXISTS projects (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        description TEXT,
        image TEXT
    )
    """)

    # DEFAULT USER
    c.execute("SELECT * FROM users")
    if not c.fetchall():
        c.execute(
            "INSERT INTO users (username, password, profile) VALUES (?, ?, ?)",
            ("admin", "1234", "")
        )

    conn.commit()
    conn.close()

# ---------------- LOGIN ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()
        conn.close()

        if user:
            session['user'] = username
            return redirect('/')
        else:
            return "Invalid credentials"

    return render_template("login.html")

# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/login')

# ---------------- HOME ----------------
@app.route('/')
def home():
    if 'user' not in session:
        return redirect('/login')

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("SELECT * FROM projects")
    projects = c.fetchall()

    c.execute("SELECT profile FROM users WHERE username=?", (session['user'],))
    profile = c.fetchone()[0]

    conn.close()

    return render_template("index.html", projects=projects, profile=profile)

# ---------------- ADD PROJECT ----------------
@app.route('/add', methods=['POST'])
def add():
    title = request.form['title']
    desc = request.form['description']
    file = request.files.get('image')

    filename = ""
    if file and file.filename != "":
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute(
        "INSERT INTO projects (title, description, image) VALUES (?, ?, ?)",
        (title, desc, filename)
    )
    conn.commit()
    conn.close()

    return redirect('/')

# ---------------- DELETE ----------------
@app.route('/delete/<int:id>')
def delete(id):
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("DELETE FROM projects WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect('/')

# ---------------- EDIT ----------------
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    if request.method == 'POST':
        title = request.form['title']
        desc = request.form['description']

        c.execute(
            "UPDATE projects SET title=?, description=? WHERE id=?",
            (title, desc, id)
        )
        conn.commit()
        conn.close()
        return redirect('/')

    c.execute("SELECT title, description FROM projects WHERE id=?", (id,))
    project = c.fetchone()
    conn.close()

    return render_template("edit.html", project=project)

# ---------------- PROFILE UPLOAD ----------------
@app.route('/upload_profile', methods=['POST'])
def upload_profile():
    file = request.files.get('profile')

    filename = ""
    if file and file.filename != "":
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute(
        "UPDATE users SET profile=? WHERE username=?",
        (filename, session['user'])
    )
    conn.commit()
    conn.close()

    return redirect('/')

# ---------------- RUN ----------------
if __name__ == "__main__":
    os.makedirs("static/uploads", exist_ok=True)
    init_db()
    app.run(debug=True)