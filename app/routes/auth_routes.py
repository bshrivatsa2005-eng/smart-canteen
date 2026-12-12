"""Authentication routes for Smart Canteen (registration, login, logout, account)."""

import re
import sqlite3

from flask import (
    Blueprint,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

from app.auth_utils import login_required
from app.db import get_db

auth_bp = Blueprint("auth", __name__)

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _is_safe_next_url(target):
    """Allow only local relative paths for post-login redirects."""
    return bool(target) and target.startswith("/") and not target.startswith("//")


def _redirect_for_role(role):
    """Return the default landing route for an authenticated user role."""
    if role == "admin":
        return redirect(url_for("admin.dashboard"))
    return redirect(url_for("main.menu"))


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    """Register a new Student account."""
    if getattr(g, "current_user", None) is not None:
        return _redirect_for_role(g.current_user["role"])

    form_data = {"full_name": "", "email": "", "roll_number": ""}

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        roll_number = request.form.get("roll_number", "").strip().upper()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        form_data = {
            "full_name": full_name,
            "email": email,
            "roll_number": roll_number,
        }

        error = None
        if not full_name or not email or not roll_number or not password:
            error = "All fields are required."
        elif not EMAIL_PATTERN.match(email):
            error = "Please enter a valid email address."
        elif len(password) < 6:
            error = "Password must be at least 6 characters long."
        elif password != confirm_password:
            error = "Passwords do not match."

        db = get_db()
        if error is None:
            existing_email = db.execute(
                "SELECT id FROM users WHERE LOWER(email) = ?",
                (email,),
            ).fetchone()
            if existing_email is not None:
                error = "An account with this email address already exists."

        if error is None:
            existing_roll = db.execute(
                "SELECT id FROM users WHERE UPPER(roll_number) = ?",
                (roll_number,),
            ).fetchone()
            if existing_roll is not None:
                error = "This college roll number is already registered."

        if error is None:
            password_hash = generate_password_hash(password)
            try:
                db.execute(
                    """
                    INSERT INTO users (full_name, email, roll_number, password_hash, role)
                    VALUES (?, ?, ?, ?, 'student')
                    """,
                    (full_name, email, roll_number, password_hash),
                )
                db.commit()
            except sqlite3.IntegrityError:
                error = "Email address or college roll number is already registered."
            else:
                flash("Registration successful! You can now log in.", "success")
                return redirect(url_for("auth.login"))

        flash(error, "error")
        return render_template("auth/register.html", form_data=form_data), 400

    return render_template("auth/register.html", form_data=form_data)


def _handle_login(is_admin_portal=False):
    """Shared login handler for /login and /admin/login."""
    if getattr(g, "current_user", None) is not None:
        return _redirect_for_role(g.current_user["role"])

    email_value = ""
    next_url = request.args.get("next", "")

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        next_url = request.form.get("next", "").strip()
        email_value = email

        if not email or not password:
            flash("Please enter both email and password.", "error")
            return (
                render_template(
                    "auth/login.html",
                    email=email_value,
                    is_admin_portal=is_admin_portal,
                    next_url=next_url,
                ),
                400,
            )

        user = get_db().execute(
            "SELECT id, full_name, email, password_hash, role FROM users WHERE LOWER(email) = ?",
            (email,),
        ).fetchone()

        if user is None or not check_password_hash(user["password_hash"], password):
            flash("Invalid email or password.", "error")
            return (
                render_template(
                    "auth/login.html",
                    email=email_value,
                    is_admin_portal=is_admin_portal,
                    next_url=next_url,
                ),
                401,
            )

        if is_admin_portal and user["role"] != "admin":
            flash("This login page is restricted to canteen Admin accounts.", "error")
            return (
                render_template(
                    "auth/login.html",
                    email=email_value,
                    is_admin_portal=True,
                    next_url=next_url,
                ),
                403,
            )

        session.clear()
        session["user_id"] = user["id"]
        session["user_name"] = user["full_name"]
        session["role"] = user["role"]

        flash(f"Welcome back, {user['full_name']}!", "success")
        if _is_safe_next_url(next_url):
            if user["role"] == "admin" or not next_url.startswith("/admin"):
                return redirect(next_url)
        return _redirect_for_role(user["role"])

    return render_template(
        "auth/login.html",
        email=email_value,
        is_admin_portal=is_admin_portal,
        next_url=next_url,
    )


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """Student and general login route."""
    return _handle_login(is_admin_portal=False)


@auth_bp.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    """Dedicated Admin login route."""
    return _handle_login(is_admin_portal=True)


@auth_bp.route("/logout", methods=["POST"])
def logout():
    """Clear the active session and redirect to the homepage."""
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("main.home"))


@auth_bp.route("/account")
@login_required
def account():
    """Protected account summary page for authenticated Students and Admin."""
    return render_template("auth/account.html", user=g.current_user)
