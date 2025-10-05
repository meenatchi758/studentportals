from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3
from flask_mail import Mail, Message

app = Flask(__name__)
app.secret_key = "secret123"

# Email configuration (use your credentials)
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'dmeenatchi.365@gmail.com'
app.config['MAIL_PASSWORD'] = 'ahly sbrf hkad ubye'
mail = Mail(app)

# Database setup
def init_db():
    conn = sqlite3.connect('students.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS students
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT, email TEXT, phone TEXT, course TEXT, status TEXT)''')
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        course = request.form['course']

        conn = sqlite3.connect('students.db')
        c = conn.cursor()
        c.execute("INSERT INTO students (name, email, phone, course, status) VALUES (?, ?, ?, ?, ?)",
                  (name, email, phone, course, "Pending"))
        conn.commit()
        conn.close()

        flash("Registration submitted successfully! Await admin approval.", "success")
        return render_template('success.html', name=name)
    return render_template('register.html')

@app.route('/admin', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        if request.form['username'] == "admin" and request.form['password'] == "admin123":
            session['admin'] = True
            return redirect(url_for('admin_dashboard'))
        else:
            flash("Invalid credentials!", "danger")
    return render_template('admin_login.html')

@app.route('/admin/dashboard')
def admin_dashboard():
    if 'admin' not in session:
        return redirect(url_for('admin_login'))

    conn = sqlite3.connect('students.db')
    c = conn.cursor()
    c.execute("SELECT * FROM students")
    data = c.fetchall()
    conn.close()
    return render_template('admin_dashboard.html', students=data)

@app.route('/approve/<int:student_id>')
def approve(student_id):
    conn = sqlite3.connect('students.db')
    c = conn.cursor()
    c.execute("UPDATE students SET status='Approved' WHERE id=?", (student_id,))
    c.execute("SELECT email, name FROM students WHERE id=?", (student_id,))
    email, name = c.fetchone()
    conn.commit()
    conn.close()

    # Send Email
    msg = Message("Admission Approved", sender=app.config['MAIL_USERNAME'], recipients=[email])
    msg.body = f"Dear {name}, your admission has been approved. Welcome aboard!"
    mail.send(msg)

    flash("Student approved and notified via email!", "success")
    return redirect(url_for('admin_dashboard'))

@app.route('/reject/<int:student_id>')
def reject(student_id):
    conn = sqlite3.connect('students.db')
    c = conn.cursor()
    c.execute("UPDATE students SET status='Rejected' WHERE id=?", (student_id,))
    c.execute("SELECT email, name FROM students WHERE id=?", (student_id,))
    email, name = c.fetchone()
    conn.commit()
    conn.close()

    msg = Message("Admission Rejected", sender=app.config['MAIL_USERNAME'], recipients=[email])
    msg.body = f"Dear {name}, unfortunately your admission was not approved."
    mail.send(msg)

    flash("Student rejected and notified via email!", "warning")
    return redirect(url_for('admin_dashboard'))

@app.route('/logout')
def logout():
    session.pop('admin', None)
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
