import sqlite3
from datetime import timedelta
from urllib.parse import urljoin, urlparse

from flask import Flask, flash, redirect, render_template, request, session, url_for
from flask_wtf.csrf import CSRFError
from werkzeug.security import check_password_hash, generate_password_hash

from config import Config
from database import close_db, get_db, init_db

app = Flask(__name__)
app.config.from_object(Config)

# Flask-WTF protects all POST forms against CSRF.
from flask_wtf.csrf import CSRFProtect
csrf = CSRFProtect(app)

app.teardown_appcontext(close_db)

with app.app_context():
    init_db()


def is_safe_url(target):
    """Allow only redirects back to this website."""
    if not target:
        return False
    ref_url = urlparse(request.host_url)
    test_url = urlparse(urljoin(request.host_url, target))
    return test_url.scheme in ("http", "https") and ref_url.netloc == test_url.netloc


def login_required(view):
    from functools import wraps

    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please sign in to access that page.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped_view


@app.after_request
def security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    response.headers["Cache-Control"] = "no-store" if request.endpoint in {
        "login", "register", "dashboard", "profile", "logout"
    } else response.headers.get("Cache-Control", "no-cache")
    return response


@app.route("/")
def index():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not full_name or not email or not password or not confirm_password:
            flash("Please complete all fields.", "danger")
        elif len(full_name) < 2:
            flash("Please enter a valid full name.", "danger")
        elif len(password) < 8:
            flash("Password must contain at least 8 characters.", "danger")
        elif password != confirm_password:
            flash("Passwords do not match.", "danger")
        else:
            db = get_db()
            existing = db.execute(
                "SELECT id FROM users WHERE email = ?", (email,)
            ).fetchone()
            if existing:
                flash("An account with this email already exists.", "danger")
            else:
                db.execute(
                    "INSERT INTO users (full_name, email, password_hash) VALUES (?, ?, ?)",
                    (full_name, email, generate_password_hash(password))
                )
                db.commit()
                flash("Your account has been created. Please sign in.", "success")
                return redirect(url_for("login"))

    return render_template("register.html", company=app.config)


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        remember = request.form.get("remember") == "on"

        user = get_db().execute(
            "SELECT id, full_name, email, password_hash FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        if user and check_password_hash(user["password_hash"], password):
            # Clear any previous session data before creating a fresh session.
            session.clear()
            session["user_id"] = user["id"]
            session["user_name"] = user["full_name"]
            session["user_email"] = user["email"]
            session.permanent = remember
            app.permanent_session_lifetime = timedelta(days=7 if remember else 1)

            next_page = request.args.get("next")
            flash(f"Welcome back, {user['full_name']}!", "success")
            if next_page and is_safe_url(next_page):
                return redirect(next_page)
            return redirect(url_for("dashboard"))

        flash("Invalid email or password. Please try again.", "danger")

    return render_template("login.html", company=app.config)


@app.route("/dashboard")
@login_required
def dashboard():
    db = get_db()
    total_users = db.execute("SELECT COUNT(*) AS count FROM users").fetchone()["count"]
    recent_users = db.execute(
        "SELECT full_name, email, created_at FROM users ORDER BY created_at DESC LIMIT 5"
    ).fetchall()
    current_user = db.execute(
        "SELECT id, full_name, email, created_at FROM users WHERE id = ?",
        (session["user_id"],)
    ).fetchone()

    services = [
        ("Structural Fabrication", "Reliable fabrication support for industrial and commercial projects.", "building-2"),
        ("Industrial Sheds", "Practical structural solutions for a range of industrial spaces.", "warehouse"),
        ("Custom Fabrication", "Fabrication work planned around project requirements.", "settings"),
        ("Steel Structures", "Structural steel solutions with attention to quality.", "layers"),
        ("Welding Services", "Professional welding and assembly support.", "flame"),
        ("Project Support", "Coordinated support from planning through execution.", "clipboard-check"),
    ]

    return render_template(
        "home.html",
        company=app.config,
        total_users=total_users,
        recent_users=recent_users,
        current_user=current_user,
        services=services
    )


@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    db = get_db()
    user = db.execute(
        "SELECT id, full_name, email, password_hash, created_at FROM users WHERE id = ?",
        (session["user_id"],)
    ).fetchone()

    if request.method == "POST":
        action = request.form.get("action")
        if action == "update_name":
            full_name = request.form.get("full_name", "").strip()
            if len(full_name) < 2:
                flash("Please enter a valid name.", "danger")
            else:
                db.execute("UPDATE users SET full_name = ? WHERE id = ?", (full_name, user["id"]))
                db.commit()
                session["user_name"] = full_name
                flash("Your profile name has been updated.", "success")
                return redirect(url_for("profile"))

        elif action == "update_password":
            current_password = request.form.get("current_password", "")
            new_password = request.form.get("new_password", "")
            confirm_password = request.form.get("confirm_password", "")
            if not check_password_hash(user["password_hash"], current_password):
                flash("Your current password is incorrect.", "danger")
            elif len(new_password) < 8:
                flash("New password must contain at least 8 characters.", "danger")
            elif new_password != confirm_password:
                flash("New passwords do not match.", "danger")
            else:
                db.execute(
                    "UPDATE users SET password_hash = ? WHERE id = ?",
                    (generate_password_hash(new_password), user["id"])
                )
                db.commit()
                flash("Your password has been updated.", "success")
                return redirect(url_for("profile"))

    return render_template("profile.html", company=app.config, user=user)


@app.route("/forgot-password")
def forgot_password():
    return render_template("forgot_password.html", company=app.config)


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    session.clear()
    flash("You have been signed out successfully.", "success")
    return redirect(url_for("login"))


@app.errorhandler(CSRFError)
def handle_csrf_error(error):
    flash("Your form session expired. Please try again.", "warning")
    return redirect(url_for("login"))


@app.errorhandler(404)
def not_found(error):
    return render_template("404.html", company=app.config), 404


if __name__ == "__main__":
    app.run(debug=app.config.get("DEBUG", False))
