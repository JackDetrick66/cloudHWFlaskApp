from flask import Flask, render_template, request, redirect, url_for
import sqlite3, os

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'mydatabase.db')
UPLOAD_FOLDER = '/var/www/html/flaskapp/uploads'
def get_db():
    return sqlite3.connect(DB_PATH)

def init_db():
    conn = get_db()
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            username TEXT,
            password TEXT,
            firstname TEXT,
            lastname TEXT,
            email TEXT,
	    address TEXT
        )
    ''')
    conn.commit()
    conn.close()

@app.route('/')
def index():
    return render_template('register.html')

@app.route('/relogin', methods=['GET','POST'])
def relogin():
    if request.method == 'GET':
        return render_template('relogin.html')
    file = request.files.get('file')
    word_count = 0
    file = request.files.get('file')
    word_count = 0
    if file and file.filename:
        text = file.read().decode('utf-8')
        word_count = len(text.split())
        file.seek(0)  # reset pointer before saving
        filename = file.filename
        os.makedirs(UPLOAD_FOLDER, exist_ok=True)
        file.save(os.path.join(UPLOAD_FOLDER, filename))
    else:
        print("filee not here")
    print(f"file word count: {word_count}")
    conn = get_db()
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (
            request.form['username'],
            request.form['password']
        )
    )
    user = c.fetchone()
    conn.close()
    if user is None:
        return "Invalid credentials", 401
    return render_template('profile.html', user=user, words=word_count)

@app.route('/register', methods=['POST'])
def register():
    conn = get_db()
    c = conn.cursor()
    c.execute(
        "INSERT INTO users VALUES (?, ?, ?, ?, ?, ?)",
        (
            request.form['username'],
            request.form['password'],
            request.form['firstname'],
            request.form['lastname'],
            request.form['email'],
            request.form['address']
        )
    )
    conn.commit()
    conn.close()

    return redirect(url_for('profile', username=request.form['username']))

@app.route('/profile/<username>')
def profile(username):
    conn = get_db()
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username=?", (username,))
    user = c.fetchone()
    conn.close()

    return render_template('profile.html', user=user)

if __name__ == '__main__':
    app.run(debug=True)
