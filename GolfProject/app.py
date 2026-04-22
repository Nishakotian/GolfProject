from flask import Flask, render_template, request, redirect, session
import sqlite3
import random

app = Flask(__name__)
app.secret_key = "secret"

def init_db():
    conn = sqlite3.connect('database.db')
    conn.execute('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, email TEXT, password TEXT, plan TEXT)')
    conn.execute('CREATE TABLE IF NOT EXISTS scores (id INTEGER PRIMARY KEY, user_id INTEGER, score INTEGER)')
    conn.close()

init_db()

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        conn = sqlite3.connect('database.db')
        user = conn.execute('SELECT * FROM users WHERE email=? AND password=?', (email, password)).fetchone()
        conn.close()

        if user:
            session['user_id'] = user[0]
            return redirect('/dashboard')
    return render_template('login.html')


@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        plan = request.form['plan']
        payment = request.form['payment']   # ✅ added

        conn = sqlite3.connect('database.db')
        conn.execute('INSERT INTO users (name,email,password,plan) VALUES (?,?,?,?)', (name,email,password,plan))
        conn.commit()
        conn.close()

        return redirect('/')
    return render_template('register.html')


@app.route('/dashboard', methods=['GET','POST'])
def dashboard():
    if 'user_id' not in session:
        return redirect('/')

    user_id = session['user_id']
    conn = sqlite3.connect('database.db')

    if request.method == 'POST':
        score = int(request.form['score'])

        scores = conn.execute('SELECT * FROM scores WHERE user_id=?', (user_id,)).fetchall()

        if len(scores) >= 5:
            oldest = scores[0][0]
            conn.execute('DELETE FROM scores WHERE id=?', (oldest,))

        conn.execute('INSERT INTO scores (user_id, score) VALUES (?,?)', (user_id, score))
        conn.commit()

    user = conn.execute('SELECT plan FROM users WHERE id=?', (user_id,)).fetchone()
    scores = conn.execute('SELECT score FROM scores WHERE user_id=?', (user_id,)).fetchall()
    conn.close()

    return render_template('dashboard.html', scores=scores, plan=user[0])


@app.route('/draw')
def draw():
    user_id = session['user_id']

    conn = sqlite3.connect('database.db')
    scores = [s[0] for s in conn.execute('SELECT score FROM scores WHERE user_id=?', (user_id,))]
    conn.close()

    draw_numbers = random.sample(range(1,46),5)
    matches = len(set(scores) & set(draw_numbers))

    if matches == 5:
        result = "🎉 Jackpot Winner (Monthly Draw)"
    elif matches == 4:
        result = "🔥 Medium Prize"
    elif matches == 3:
        result = "👍 Small Prize"
    else:
        result = "😢 No Win"

    return render_template('result.html', draw=draw_numbers, result=result)


@app.route('/admin')
def admin():
    conn = sqlite3.connect('database.db')
    users = conn.execute('SELECT name,email,plan FROM users').fetchall()
    conn.close()
    return render_template('admin.html', users=users)


@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')


app.run(debug=True)