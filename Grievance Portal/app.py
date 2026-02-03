from flask import Flask, render_template, request, redirect, session
import mysql.connector

app = Flask(__name__)
app.secret_key = "secret_key"

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="grievance_db"
    )

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = request.form['role']
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("INSERT INTO users (username,password,role) VALUES (%s,%s,%s)",
                    (username,password,role))
        conn.commit()
        conn.close()
        return redirect('/login')
    return render_template('register.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username=%s AND password=%s",(username,password))
        user = cur.fetchone()
        conn.close()
        if user:
            session['username'] = user[1]
            session['role'] = user[3]
            return redirect('/')
        else:
            return "Invalid credentials"
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

# Student complaint submit
@app.route('/complaint', methods=['GET','POST'])
def complaint():
    if 'role' in session and session['role'] == 'student':
        if request.method == 'POST':
            subject = request.form['subject']
            description = request.form['description']
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute("INSERT INTO complaints (student_name,subject,description) VALUES (%s,%s,%s)",
                        (session['username'],subject,description))
            conn.commit()
            conn.close()
            return redirect('/')
        return render_template('complaint.html')
    return "Access Denied"

# Staff view complaints
@app.route('/view')
def view():
    if 'role' in session and session['role'] == 'staff':
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM complaints")
        data = cur.fetchall()
        conn.close()
        return render_template('view.html', complaints=data)
    return "Access Denied"

# Staff resolve complaint
@app.route('/resolve/<int:id>')
def resolve(id):
    if 'role' in session and session['role'] == 'staff':
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("UPDATE complaints SET status='Resolved' WHERE id=%s",(id,))
        conn.commit()
        conn.close()
        return redirect('/view')
    return "Access Denied"

if __name__ == '__main__':
    app.run(debug=True)
