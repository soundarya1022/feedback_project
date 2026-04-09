from flask import Flask, render_template, request, redirect, session, flash
import mysql.connector

app = Flask(__name__)
app.secret_key = "secret123"  # 🔐 Session secret

# Connect to MySQL
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="feedback_db"
)

# 🟢 HOME PAGE
@app.route('/')
def home():
    with db.cursor(dictionary=True) as cursor:
        cursor.execute("SELECT COUNT(*) AS total FROM feedback")
        total = cursor.fetchone()['total']

        if total == 0:
            avg = 0
            positive = 0
            negative = 0
        else:
            cursor.execute("SELECT AVG(rating) AS avg_rating FROM feedback")
            avg = round(cursor.fetchone()['avg_rating'], 1)

            cursor.execute("SELECT COUNT(*) AS pos_count FROM feedback WHERE rating >= 4")
            pos_count = cursor.fetchone()['pos_count']

            cursor.execute("SELECT COUNT(*) AS neg_count FROM feedback WHERE rating <= 2")
            neg_count = cursor.fetchone()['neg_count']

            positive = round((pos_count / total) * 100, 1)
            negative = round((neg_count / total) * 100, 1)

    return render_template('home.html', total=total, avg=avg, positive=positive, negative=negative)

# 🟡 SURVEY PAGE
@app.route('/survey')
def survey():
    return render_template('survey.html')

# 🔵 SUBMIT FEEDBACK
@app.route('/submit', methods=['POST'])
def submit():
    name = request.form['name']
    email = request.form['email']
    rating = int(request.form['rating'])
    message = request.form['message']

    with db.cursor() as cursor:
        sql = "INSERT INTO feedback (name, email, rating, message) VALUES (%s, %s, %s, %s)"
        cursor.execute(sql, (name, email, rating, message))
        db.commit()

    flash("Feedback submitted successfully ✅", "success")
    return redirect('/')

# 🔑 LOGIN
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username == "admin" and password == "1234":
            session['admin'] = True
            return redirect('/admin')
        else:
            flash("Invalid Login ❌", "danger")

    return render_template('login.html')

# 🔴 LOGOUT
@app.route('/logout')
def logout():
    session.pop('admin', None)
    flash("Logged out successfully ✅", "info")
    return redirect('/')

# 🟣 ADMIN PAGE
@app.route('/admin')
def admin():
    if not session.get('admin'):
        return redirect('/login')

    with db.cursor(dictionary=True) as cursor:
        cursor.execute("SELECT * FROM feedback")
        data = cursor.fetchall()

    if data is None:
        data = []

    return render_template('admin.html', data=data)

# ✏️ EDIT FEEDBACK
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    if not session.get('admin'):
        return redirect('/login')

    with db.cursor(dictionary=True) as cursor:
        if request.method == 'POST':
            name = request.form['name']
            email = request.form['email']
            rating = int(request.form['rating'])
            message = request.form['message']

            sql = "UPDATE feedback SET name=%s, email=%s, rating=%s, message=%s WHERE id=%s"
            cursor.execute(sql, (name, email, rating, message, id))
            db.commit()
            flash("Feedback updated successfully ✏️", "success")
            return redirect('/admin')
        else:
            cursor.execute("SELECT * FROM feedback WHERE id=%s", (id,))
            feedback = cursor.fetchone()

    if not feedback:
        flash("Feedback not found ❌", "danger")
        return redirect('/admin')

    return render_template('edit.html', feedback=feedback)

# 🗑 DELETE FEEDBACK
@app.route('/delete/<int:id>', methods=['POST'])
def delete(id):
    if not session.get('admin'):
        return redirect('/login')

    with db.cursor() as cursor:
        cursor.execute("DELETE FROM feedback WHERE id=%s", (id,))
        db.commit()

    flash("Feedback deleted successfully 🗑️", "success")
    return redirect('/admin')

# 🟠 DASHBOARD
@app.route('/dashboard')
def dashboard():
    with db.cursor() as cursor:
        cursor.execute("SELECT rating, COUNT(*) AS count FROM feedback GROUP BY rating")
        data = cursor.fetchall()

    ratings = [1, 2, 3, 4, 5]
    counts = [0, 0, 0, 0, 0]

    for row in data:
        rating = row[0]
        count = row[1]
        counts[rating - 1] = count

    return render_template('dashboard.html', ratings=ratings, counts=counts)

# 🚀 RUN APP
if __name__ == '__main__':
    app.run(debug=True)