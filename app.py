from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_session import Session
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import sqlite3
import os
import random
import string
from datetime import datetime

app = Flask(__name__)

# Configure session
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Secret key for sessions
app.secret_key = os.urandom(24)

DATABASE = "watiq.db"


def get_db():
    """Get database connection."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize the database with tables."""
    conn = get_db()
    cursor = conn.cursor()

    # Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cin TEXT UNIQUE NOT NULL,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Service requests table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tracking_id TEXT UNIQUE NOT NULL,
            user_cin TEXT NOT NULL,
            service_type TEXT NOT NULL,
            phone TEXT NOT NULL,
            details TEXT,
            status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_cin) REFERENCES users(cin)
        )
    """)

    # Insert sample data for demo purposes
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        # Sample user: CIN 12345678, password: password123
        sample_hash = generate_password_hash("password123")
        cursor.execute("""
            INSERT INTO users (cin, first_name, last_name, email, password_hash)
            VALUES (?, ?, ?, ?, ?)
        """, ("12345678", "Ahmed", "Ben Ali", "ahmed@email.com", sample_hash))

    conn.commit()
    conn.close()


def generate_tracking_id():
    """Generate a unique tracking ID."""
    return "WTQ-" + "".join(random.choices(string.ascii_uppercase + string.digits, k=6))


def login_required(f):
    """Decorator to require login for certain routes."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_cin" not in session:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for("index"))
        return f(*args, **kwargs)
    return decorated_function


@app.route("/")
def index():
    """Home page."""
    user = None
    if "user_cin" in session:
        conn = get_db()
        user = conn.execute(
            "SELECT * FROM users WHERE cin = ?", (session["user_cin"],)
        ).fetchone()
        conn.close()
    return render_template("index.html", user=user, stats={})


@app.route("/register", methods=["POST"])
def register():
    """Handle user registration."""
    first_name = request.form.get("first_name", "").strip()
    last_name = request.form.get("last_name", "").strip()
    cin = request.form.get("cin", "").strip()
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "")

    # Validation
    if not all([first_name, last_name, cin, email, password]):
        return jsonify({"success": False, "message": "All fields are required."}), 400

    if len(cin) != 8 or not cin.isdigit():
        return jsonify({"success": False, "message": "CIN must be 8 digits."}), 400

    if len(password) < 8:
        return jsonify({"success": False, "message": "Password must be at least 8 characters."}), 400

    conn = get_db()
    cursor = conn.cursor()

    # Check if CIN already exists
    cursor.execute("SELECT * FROM users WHERE cin = ?", (cin,))
    if cursor.fetchone():
        conn.close()
        return jsonify({"success": False, "message": "This CIN is already registered."}), 400

    # Check if email already exists
    cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
    if cursor.fetchone():
        conn.close()
        return jsonify({"success": False, "message": "This email is already registered."}), 400

    # Hash password and insert user
    password_hash = generate_password_hash(password)
    cursor.execute("""
        INSERT INTO users (cin, first_name, last_name, email, password_hash)
        VALUES (?, ?, ?, ?, ?)
    """, (cin, first_name, last_name, email, password_hash))

    conn.commit()
    conn.close()

    # Log the user in
    session["user_cin"] = cin

    return jsonify({
        "success": True,
        "message": f"Welcome, {first_name} {last_name}!",
        "user": {"first_name": first_name, "last_name": last_name, "cin": cin}
    })


@app.route("/login", methods=["POST"])
def login():
    """Handle user login."""
    cin = request.form.get("cin", "").strip()
    password = request.form.get("password", "")

    if not cin or not password:
        return jsonify({"success": False, "message": "Please enter both CIN and password."}), 400

    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE cin = ?", (cin,)).fetchone()
    conn.close()

    if not user or not check_password_hash(user["password_hash"], password):
        return jsonify({"success": False, "message": "Invalid CIN or password."}), 401

    session["user_cin"] = cin

    return jsonify({
        "success": True,
        "message": f"Welcome back, {user['first_name']}!",
        "user": {"first_name": user["first_name"], "last_name": user["last_name"], "cin": cin}
    })


@app.route("/logout")
def logout():
    """Log out the user."""
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))


@app.route("/submit-request", methods=["POST"])
@login_required
def submit_request():
    """Handle service request submission."""
    service_type = request.form.get("service_type", "").strip()
    phone = request.form.get("phone", "").strip()
    details = request.form.get("details", "").strip()

    if not service_type or not phone:
        return jsonify({"success": False, "message": "Service type and phone number are required."}), 400

    tracking_id = generate_tracking_id()
    user_cin = session["user_cin"]

    conn = get_db()
    cursor = conn.cursor()

    # Ensure unique tracking ID
    while True:
        cursor.execute("SELECT * FROM requests WHERE tracking_id = ?", (tracking_id,))
        if not cursor.fetchone():
            break
        tracking_id = generate_tracking_id()

    cursor.execute("""
        INSERT INTO requests (tracking_id, user_cin, service_type, phone, details)
        VALUES (?, ?, ?, ?, ?)
    """, (tracking_id, user_cin, service_type, phone, details))

    conn.commit()
    conn.close()

    return jsonify({
        "success": True,
        "message": "Request submitted successfully!",
        "tracking_id": tracking_id
    })


@app.route("/dashboard")
@login_required
def dashboard():
    """User dashboard showing their requests."""
    conn = get_db()
    user = conn.execute(
        "SELECT * FROM users WHERE cin = ?", (session["user_cin"],)
    ).fetchone()

    requests_list = conn.execute("""
        SELECT * FROM requests WHERE user_cin = ? ORDER BY created_at DESC
    """, (session["user_cin"],)).fetchall()

    conn.close()

    return render_template("dashboard.html", user=user, requests=requests_list)


@app.route("/track/<tracking_id>")
def track_request(tracking_id):
    """Track a request by its tracking ID."""
    conn = get_db()
    req = conn.execute(
        "SELECT * FROM requests WHERE tracking_id = ?", (tracking_id,)
    ).fetchone()
    conn.close()

    if not req:
        flash("Tracking ID not found.", "error")
        return redirect(url_for("index"))

    return render_template("track.html", request_data=req)


@app.route("/api/user")
def get_user():
    """API endpoint to get current user info."""
    if "user_cin" not in session:
        return jsonify({"logged_in": False})

    conn = get_db()
    user = conn.execute(
        "SELECT cin, first_name, last_name, email FROM users WHERE cin = ?",
        (session["user_cin"],)
    ).fetchone()
    conn.close()

    if user:
        return jsonify({
            "logged_in": True,
            "user": dict(user)
        })
    return jsonify({"logged_in": False})


@app.route("/api/stats")
def get_stats():
    """API endpoint to get platform statistics."""
    conn = get_db()
    total_requests = conn.execute("SELECT COUNT(*) FROM requests").fetchone()[0]
    total_users = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    conn.close()

    return jsonify({
        "total_requests": total_requests,
        "total_users": total_users,
        "satisfaction_rate": 98
    })


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
