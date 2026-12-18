
import sqlite3
from flask import Flask, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "learning_path_secret"

def connect():
    return sqlite3.connect("learning.db")

with connect() as db:
    db.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        username TEXT UNIQUE,
        password TEXT
    )
    """)

def page(content):
    return """
    <html>
    <head>
    <title>AI Learning Path</title>
    <style>
    body {
      font-family: Arial;
      background: #eeeaff;
      text-align: center;
      padding: 30px;
    }
    .box {
      background: white;
      padding: 30px;
      margin: auto;
      max-width: 420px;
      border-radius: 15px;
      box-shadow: 0 3px 15px #bbb;
    }
    input {
      padding: 12px;
      margin: 8px;
      width: 85%;
    }
    button {
      background: #6234db;
      color: white;
      padding: 12px 30px;
      border: 0;
      border-radius: 8px;
    }
    a { color: #6234db; }
    </style>
    </head>
    <body>
    <div class="box">
    """ + content + "</div></body></html>"

@app.route("/")
def home():
    return page("""
    <h1>AI Learning Path</h1>
    <h3>Your Smart Learning Partner</h3>
    <form action="/login" method="post">
    <input name="username" placeholder="Username" required>
    <input name="password" type="password"
    placeholder="Password" required>
    <button>Login</button>
    </form>
    <p>New User? <a href="/register">Register Here</a></p>
    """)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        username = request.form["username"]
        password = generate_password_hash(
            request.form["password"]
        )
        try:
            with connect() as db:
                db.execute(
                    "INSERT INTO users(name,username,password) VALUES(?,?,?)",
                    (name, username, password)
                )
            return redirect("/")
        except sqlite3.IntegrityError:
            return page("<h2>Username already exists!</h2><a href='/register'>Try Again</a>")

    return page("""
    <h1>Student Registration</h1>
    <form method="post">
    <input name="name" placeholder="Full Name" required>
    <input name="username" placeholder="Username" required>
    <input name="password" type="password"
    placeholder="Password" required>
    <button>Register</button>
    </form>
    <a href="/">Back to Login</a>
    """)

@app.route("/login", methods=["POST"])
def login():
    username = request.form["username"]
    password = request.form["password"]

    with connect() as db:
        user = db.execute(
            "SELECT * FROM users WHERE username=?",
            (username,)
        ).fetchone()

    if user and check_password_hash(user[3], password):
        session["name"] = user[1]
        return redirect("/dashboard")

    return page("<h2>Invalid Login!</h2><a href='/'>Try Again</a>")

@app.route("/dashboard")
def dashboard():
    if "name" not in session:
        return redirect("/")

    return page(f"""
    <h1>Welcome {session['name']}!</h1>
    <h2>AI Personalized Learning Path</h2>
    <h3>Your Recommended Courses</h3>
    <p>1. Python Basics</p>
    <p>2. Probability</p>
    <p>3. Pandas</p>
    <p>4. Machine Learning</p>
    <p>5. Knowledge Graphs</p>
    <h3>Learning Progress: 20%</h3>
    <a href="/logout">Logout</a>
    """)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
