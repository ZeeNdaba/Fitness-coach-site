from flask import Flask, render_template, request, redirect, url_for
import os

app = Flask(__name__)

# Store stories in a list (for simplicity; replace with a database later)
STORIES_FILE = "stories.txt"

def load_stories():
    if not os.path.exists(STORIES_FILE):
        return []
    with open(STORIES_FILE, "r") as f:
        return [line.strip().split("|") for line in f.readlines()]

def save_story(name, story):
    with open(STORIES_FILE, "a") as f:
        f.write(f"{name}|{story}\n")

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/success-stories", methods=["GET", "POST"])
def success_stories():
    if request.method == "POST":
        name = request.form.get("name")
        story = request.form.get("story")
        if name and story:
            save_story(name, story)
        return redirect(url_for("success_stories"))
    
    stories = load_stories()
    return render_template("success-stories.html", stories=stories)

if __name__ == "__main__":
    app.run(debug=True)