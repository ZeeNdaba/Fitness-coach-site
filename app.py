from flask import Flask, render_template, request, redirect, url_for
import os
import psycopg  # PostgreSQL library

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
    # Handle form submission
    if request.method == "POST":
        name = request.form.get("name")
        story = request.form.get("story")
        if name and story:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO stories (name, story) VALUES (%s, %s)", 
                (name, story)
            )
            conn.commit()
            cur.close()
            conn.close()
            return redirect(url_for('success_stories'))  # Fix #3: Redirect after POST

    # Always fetch stories (for both GET and POST-redirect)
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT name, story FROM stories ORDER BY created_at DESC;")  # Newest first
    stories = cur.fetchall()
    cur.close()
    conn.close()
    
    return render_template("success_stories.html", stories=stories)  # Fix #2: Pass stories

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
    

            
    
    