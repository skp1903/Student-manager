from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3, os
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'supersecret_dev_key_change_me'
DB = 'appdata.db'

def init_db():
    exists = os.path.exists(DB)
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL
                )''')
    c.execute('''CREATE TABLE IF NOT EXISTS students (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    usn TEXT UNIQUE NOT NULL,
                    name TEXT NOT NULL,
                    age INTEGER NOT NULL,
                    course TEXT NOT NULL
                )''')
    conn.commit()
    conn.close()

init_db()

def get_conn():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

# ---- Auth routes ----
@app.route('/')
def landing():
    if 'user' in session:
        return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/signup', methods=['GET','POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username').strip()
        password = request.form.get('password').strip()
        if not username or not password:
            flash('Username and password required', 'danger')
            return redirect(url_for('signup'))
        hashed = generate_password_hash(password)
        try:
            conn = get_conn()
            conn.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, hashed))
            conn.commit()
            conn.close()
            flash('Account created — please log in', 'success')
            return redirect(url_for('landing'))
        except sqlite3.IntegrityError:
            flash('Username already exists', 'danger')
            return redirect(url_for('signup'))
    return render_template('signup.html')

@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username').strip()
    password = request.form.get('password').strip()
    conn = get_conn()
    cur = conn.execute('SELECT * FROM users WHERE username=?', (username,))
    user = cur.fetchone()
    conn.close()
    if user and check_password_hash(user['password'], password):
        session['user'] = username
        flash('Logged in successfully', 'success')
        return redirect(url_for('dashboard'))
    flash('Invalid credentials', 'danger')
    return redirect(url_for('landing'))

@app.route('/logout')
def logout():
    session.pop('user', None)
    flash('Logged out', 'info')
    return redirect(url_for('landing'))

# ---- Dashboard ----
@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        flash('Please log in', 'warning')
        return redirect(url_for('landing'))
    return render_template('dashboard.html', user=session.get('user'))

# ---- Student CRUD and Search ----
@app.route('/add', methods=['GET','POST'])
def add_student():
    if 'user' not in session:
        return redirect(url_for('landing'))
    if request.method == 'POST':
        usn = request.form.get('usn').strip()
        name = request.form.get('name').strip()
        age = request.form.get('age').strip()
        course = request.form.get('course').strip()
        if not (usn and name and age and course):
            flash('All fields required', 'danger')
            return redirect(url_for('add_student'))
        try:
            conn = get_conn()
            conn.execute('INSERT INTO students (usn, name, age, course) VALUES (?, ?, ?, ?)',
                         (usn, name, int(age), course))
            conn.commit()
            conn.close()
            flash('Student added', 'success')
            return redirect(url_for('view_students'))
        except sqlite3.IntegrityError:
            flash('USN already exists', 'danger')
            return redirect(url_for('add_student'))
    return render_template('add.html')

@app.route('/view')
def view_students():
    if 'user' not in session:
        return redirect(url_for('landing'))
    conn = get_conn()
    cur = conn.execute('SELECT * FROM students ORDER BY id DESC')
    students = cur.fetchall()
    conn.close()
    return render_template('view.html', students=students)

@app.route('/update/<int:id>', methods=['GET','POST'])
def update_student(id):
    if 'user' not in session:
        return redirect(url_for('landing'))
    conn = get_conn()
    cur = conn.execute('SELECT * FROM students WHERE id=?', (id,))
    student = cur.fetchone()
    if not student:
        conn.close()
        flash('Student not found', 'warning')
        return redirect(url_for('view_students'))
    if request.method == 'POST':
        usn = request.form.get('usn').strip()
        name = request.form.get('name').strip()
        age = request.form.get('age').strip()
        course = request.form.get('course').strip()
        try:
            conn.execute('UPDATE students SET usn=?, name=?, age=?, course=? WHERE id=?',
                         (usn, name, int(age), course, id))
            conn.commit()
            flash('Student updated', 'success')
        except sqlite3.IntegrityError:
            flash('USN must be unique', 'danger')
        conn.close()
        return redirect(url_for('view_students'))
    conn.close()
    return render_template('update.html', student=student)

@app.route('/delete/<int:id>', methods=['POST'])
def delete_student(id):
    if 'user' not in session:
        return redirect(url_for('landing'))
    conn = get_conn()
    conn.execute('DELETE FROM students WHERE id=?', (id,))
    conn.commit()
    conn.close()
    flash('Student deleted', 'info')
    return redirect(url_for('view_students'))

@app.route('/search', methods=['GET','POST'])
def search_student():
    if 'user' not in session:
        return redirect(url_for('landing'))
    results = []
    if request.method == 'POST':
        q = request.form.get('query').strip()
        conn = get_conn()
        cur = conn.execute('SELECT * FROM students WHERE usn LIKE ? OR name LIKE ?',
                           ('%'+q+'%', '%'+q+'%'))
        results = cur.fetchall()
        conn.close()
        if not results:
            flash('No results found', 'warning')
    return render_template('search.html', students=results)

if __name__ == '__main__':
    app.run(debug=True)
