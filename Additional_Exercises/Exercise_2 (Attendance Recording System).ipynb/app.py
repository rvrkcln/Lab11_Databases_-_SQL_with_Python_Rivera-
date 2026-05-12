from flask import Flask, render_template, request, redirect, flash, url_for
import sqlite3
import os
from datetime import date

app = Flask(__name__)
app.secret_key = "lab11_secret_key_rivera"
UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Ensure the upload directory exists
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def get_db():
    conn = sqlite3.connect('attendance_system.db')
    conn.row_factory = sqlite3.Row
    return conn

# 1. Initialize Tables (Wipes old buggy data and starts fresh)
with get_db() as db:
    db.execute("DROP TABLE IF EXISTS attendance")
    db.execute("DROP TABLE IF EXISTS user_profiles")
    db.execute("CREATE TABLE user_profiles (id TEXT PRIMARY KEY, name TEXT, image_path TEXT)")
    db.execute("CREATE TABLE attendance (student_id TEXT, date TEXT, status TEXT)")

@app.route('/')
def index():
    db = get_db()
    # 2. Logic Fix: Using LEFT JOIN to ensure dashboard updates immediately
    users = db.execute("""
        SELECT up.name, up.image_path, att.date, att.status 
        FROM user_profiles up 
        LEFT JOIN attendance att ON up.id = att.student_id
        ORDER BY att.date DESC
    """).fetchall()
    return render_template('dashboard.html', users=users)

@app.route('/update', methods=['POST'])
def update_profile():
    user_id = request.form['user_id']
    name = request.form['name']
    status = request.form['status']
    file = request.files['file']
    today = date.today().strftime("%Y-%m-%d")

    if file:
        # Save image to static/uploads folder
        filename = f"user_{user_id}.jpg"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        db = get_db()
        # 3. Store in related tables
        db.execute("INSERT OR REPLACE INTO user_profiles (id, name, image_path) VALUES (?, ?, ?)", 
                   (user_id, name, filename))
        db.execute("INSERT INTO attendance (student_id, date, status) VALUES (?, ?, ?)", 
                   (user_id, today, status))
        db.commit()
        
        # 4. Requirement: Flash message
        flash(f"Success! {name} marked as {status}.")
        
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)