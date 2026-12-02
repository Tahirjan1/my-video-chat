
from flask import Flask, request, redirect, session, render_template_string
import sqlite3
import os
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key")

DB = "users.db"

def init_db():
    con = sqlite3.connect(DB)
    con.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)
    con.commit()
    con.close()

init_db()

PAGE = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>My Video Chat</title>
<style>
body {
  margin:0; font-family:Arial,sans-serif;
  background:#111827; color:white;
  display:flex; justify-content:center;
  align-items:center; min-height:100vh;
  padding:20px; box-sizing:border-box;
}
.box {
  background:#1f2937; padding:30px 22px;
  border-radius:20px; width:100%; max-width:420px;
  text-align:center; box-sizing:border-box;
}
h1 {font-size:30px;}
input {
  width:100%; padding:15px; margin:10px 0;
  border:1px solid #475569; border-radius:10px;
  background:#111827; color:white; box-sizing:border-box;
}
button {
  width:100%; padding:15px; margin-top:12px;
  border:0; border-radius:10px;
  background:#2563eb; color:white; font-size:17px;
}
a {color:#60a5fa;}
.msg {color:#fca5a5;}
</style>
</head>
<body>
<div class="box">
<h1>🎥 My Video Chat</h1>
{% if user %}
<h2>Welcome!</h2>
<p>{{ user }}</p>
<p>Your account is ready.</p>
<button onclick="location.href='/chat'">Start Video Chat</button>
<a href="/logout"><p>Logout</p></a>
{% else %}
<h2>{{ title }}</h2>
{% if msg %}<p class="msg">{{ msg }}</p>{% endif %}
<form method="POST">
<input type="email" name="email" placeholder="Email address" required>
<input type="password" name="password" placeholder="Password (6+ characters)" required>
<button type="submit">{{ title }}</button>
</form>
{% if signup %}
<p>Already have an account? <a href="/login">Login</a></p>
{% else %}
<p>New here? <a href="/signup">Create account</a></p>
{% endif %}
{% endif %}
</div>
</body>
</html>
"""

@app.route("/")
def home():
    if session.get("email"):
        return redirect("/dashboard")
    return redirect("/login")

@app.route("/signup", methods=["GET", "POST"])
def signup():
    msg = ""
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        if len(password) < 6:
            msg = "Password must be at least 6 characters."
        else:
            try:
                con = sqlite3.connect(DB)
                con.execute(
                    "INSERT INTO users (email,password) VALUES (?,?)",
                    (email, generate_password_hash(password))
                )
                con.commit()
                con.close()
                session["email"] = email
                return redirect("/dashboard")
            except sqlite3.IntegrityError:
                msg = "Email already registered. Please login."
    return render_template_string(PAGE, title="Sign Up",
                                msg=msg, signup=True, user=None)

@app.route("/login", methods=["GET", "POST"])
def login():
    msg = ""
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        con = sqlite3.connect(DB)
        row = con.execute(
            "SELECT password FROM users WHERE email=?", (email,)
        ).fetchone()
        con.close()
        if row and check_password_hash(row[0], password):
            session["email"] = email
            return redirect("/dashboard")
        msg = "Incorrect email or password."
    return render_template_string(PAGE, title="Login",
                                msg=msg, signup=False, user=None)

@app.route("/dashboard")
def dashboard():
    if not session.get("email"):
        return redirect("/login")
    return render_template_string(PAGE, title="Dashboard",
                                msg="", signup=False,
                                user=session["email"])

@app.route("/chat")
def chat():
    if not session.get("email"):
        return redirect("/login")
    return "<h1>Video Chat coming soon!</h1><a href='/dashboard'>Back</a>"

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():
    msg = ""

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "admin123":
            session["is_admin"] = True
            return redirect("/admin")

        msg = "Wrong Admin Username or Password"

    return """
    <h1>Admin Login</h1>
    <form method="POST">
        <input name="username" placeholder="Admin Username" required>
        <input name="password" type="password" placeholder="Admin Password" required>
        <button type="submit">Login</button>
    </form>
    <p>""" + msg + """</p>
    """


@app.route("/admin")
def admin():
    if not session.get("is_admin"):
        return redirect("/admin-login")

    con = sqlite3.connect(DB)
    users = con.execute("SELECT id, email FROM users").fetchall()
    con.close()

    rows = "".join(
        f"<tr><td>{u[0]}</td><td>{u[1]}</td></tr>"
        for u in users
    )

    return f"""
    <h2>Registered Users</h2>
    <p>Total users: {len(users)}</p>
    <table border="1" cellpadding="10">
        <tr><th>ID</th><th>Email</th></tr>
        {rows}
    </table>
    <br><a href="/admin-logout">Admin Logout</a>
    """


@app.route("/admin-logout")
def admin_logout():
    session.pop("is_admin", None)
    return redirect("/admin-login")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
