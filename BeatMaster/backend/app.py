import os
import sys
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from backend.database import get_connection, create_tables
from backend.models.game import GameSession

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "frontend"),
    static_folder=os.path.join(BASE_DIR, "frontend"),
    static_url_path="/static",
)
app.secret_key = os.getenv("SECRET_KEY", "dev-only-change-this-secret")

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not all([full_name, username, email, password]):
            flash("Please complete every field.")
            return render_template("register.html")
        if len(password) < 8:
            flash("Password must contain at least 8 characters.")
            return render_template("register.html")
        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute(
                "INSERT INTO users (full_name, username, email, password_hash) VALUES (?,?,?,?)",
                (full_name, username, email, generate_password_hash(password)),
            )
            conn.commit()
            flash("Registration successful. Please log in.")
            return redirect(url_for("login"))
        except Exception:
            conn.rollback()
            flash("That username or email may already be registered.")
        finally:
            cur.close()
            conn.close()
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        identity = request.form.get("identity", "").strip()
        password = request.form.get("password", "")
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username=? OR email=?", (identity, identity.lower()))
        user = cur.fetchone()
        cur.close()
        conn.close()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["user_id"]
            session["username"] = user["username"]
            session["full_name"] = user["full_name"]
            return redirect(url_for("dashboard"))
        flash("Invalid username/email or password.")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

@app.route("/dashboard")
@login_required
def dashboard():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT COUNT(*) AS games, COALESCE(MAX(score),0) AS best_score "
        "FROM game_sessions WHERE user_id=?", (session["user_id"],)
    )
    stats = cur.fetchone()
    cur.close()
    conn.close()
    return render_template("dashboard.html", stats=stats)

@app.route("/game")
@login_required
def game():
    return render_template("game.html")

@app.route("/api/save-score", methods=["POST"])
@login_required
def save_score():
    data = request.get_json(silent=True) or {}
    try:
        score = max(0, min(int(data.get("score", 0)), 1000000))
        accuracy = max(0.0, min(float(data.get("accuracy", 0)), 100.0))
        perfect = max(0, int(data.get("perfect", 0)))
        good = max(0, int(data.get("good", 0)))
        miss = max(0, int(data.get("miss", 0)))
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid score data"}), 400

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO game_sessions (user_id, score, accuracy, perfect_count, good_count, miss_count) "
        "VALUES (?,?,?,?,?,?)",
        (session["user_id"], score, accuracy, perfect, good, miss),
    )
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"message": "Score saved successfully"})

@app.route("/leaderboard")
def leaderboard():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT u.username, MAX(g.score) AS best_score "
        "FROM game_sessions g JOIN users u ON u.user_id=g.user_id "
        "GROUP BY u.user_id, u.username ORDER BY best_score DESC LIMIT 10"
    )
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("leaderboard.html", rows=rows)

if __name__ == "__main__":
    create_tables()
    app.run(debug=True)
