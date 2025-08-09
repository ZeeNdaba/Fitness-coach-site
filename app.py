import os
from flask import Flask, render_template, request, redirect, url_for
import psycopg  # PostgreSQL library
import smtplib
from email.message import EmailMessage
import re


app = Flask(__name__)

# Load database URL from environment variable (Render provides this automatically)
DATABASE_URL = os.environ.get('DATABASE_URL')

def get_db_connection():
    try:
        conn = psycopg.connect(DATABASE_URL, sslmode='require')  # Fix: 'sslmodes' → 'sslmode'
        return conn
    except Exception as e:
        print(f"DB Connection Error: {e}")  # Check Render logs for this
        raise

def init_db():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS stories (
            id SERIAL PRIMARY KEY,
            name TEXT NOT NULL,
            story TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)
    conn.commit()
    cur.close()
    conn.close()

# Call this when starting your app
init_db()

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/success_stories", methods=["GET", "POST"])
def success_stories():
    if request.method == "POST":
        name = request.form.get("name")
        story = request.form.get("story")
        print(f"Form data received: {name}, {story}")  # Debug log
        
        if name and story:
            try:
                conn = get_db_connection()
                cur = conn.cursor()
                cur.execute(
                    "INSERT INTO stories (name, story) VALUES (%s, %s)", 
                    (name, story)
                )
                conn.commit()
                print("Story saved successfully!")  # Debug log
                return redirect(url_for('success_stories'))
            except Exception as e:
                print(f"Database error: {e}")  # Debug log
            finally:
                cur.close()
                conn.close()

    # Always fetch stories (for both GET and POST-redirect)
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT name, story FROM stories ORDER BY created_at DESC;")  # Newest first
    stories = cur.fetchall()
    cur.close()
    conn.close()
    
    return render_template("success_stories.html", stories=stories)  # Fix #2: Pass stories

def send_email(name, email, message):
    msg = EmailMessage()
    msg.set_content(f"""
    New message from your website:

    Name: {name}
    Email: {email}
    Message: {message}
    """)

    msg['Subject'] = f"New contact from {name}"
    msg['From'] = os.getenv("EMAIL_USER")
    msg['To'] = os.getenv("EMAIL_USER")

    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(os.getenv("EMAIL_USER"), os.getenv("EMAIL_PASSWORD"))
            smtp.send_message(msg)
            print("Email sent successfully!")
    except Exception as e:
        print(f"SMTP Error: {e}")
        raise  # Helps debug in Flask # Check logs
        
@app.route("/contact", methods=["POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        message = request.form.get("message")
    
        if not all([name, email, message]):
            return "Missing fields", 400
        
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            return "Invalid email format", 400

        try:
            send_email(name, email, message)
            return redirect(url_for('home'))  # <-- Returns to homepage
        except Exception as e:
            print(f"Email Failed to Send: {e}")
            return f"<script>alert('Error: {e}'); window.history.back();</script>"  # <-- Shows popup
        
   

@app.route("/check_stories")
def check_stories():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM stories;")
    stories = cur.fetchall()
    return f"Stories in DB: {stories}"  # Shows raw data

@app.route("/test_db")  
def test_db():  
    try:  
        conn = get_db_connection()  
        cur = conn.cursor()  
        cur.execute("INSERT INTO stories (name, story) VALUES ('TEST', 'Does this save?')")  
        conn.commit()  
        return "Test data added!"  
    except Exception as e:  
        return f"Error: {str(e)}"  

with app.app_context():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS stories (
            id SERIAL PRIMARY KEY,
            name TEXT NOT NULL,
            story TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    cur.close()
    conn.close()


            
    
    