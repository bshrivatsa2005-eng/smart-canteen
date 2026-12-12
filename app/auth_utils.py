"""Authentication and role-based access control helpers for Smart Canteen."""

from functools import wraps

from flask import abort, flash, g, redirect, request, session, url_for

from app.db import get_db


def load_logged_in_user():
    """Load the currently logged-in user into flask.g from the session."""
    user_id = session.get("user_id")
    if user_id is None:
        g.current_user = None
        return

    user = get_db().execute(
        "SELECT id, full_name, email, roll_number, role, created_at FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()

    if user is None:
        session.clear()
        g.current_user = None
    else:
        g.current_user = user


def login_required(view):
    """Require an authenticated user session before accessing a view."""

    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if session.get("user_id") is None or getattr(g, "current_user", None) is None:
            flash("Please log in to access this page.", "info")
            return redirect(url_for("auth.login", next=request.path))
        return view(*args, **kwargs)

    return wrapped_view


def admin_required(view):
    """Require an authenticated Admin user; return 403 Forbidden for non-admins."""

    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if session.get("user_id") is None or getattr(g, "current_user", None) is None:
            flash("Please log in with an Admin account to access this page.", "info")
            return redirect(url_for("auth.admin_login", next=request.path))
        if g.current_user["role"] != "admin":
            abort(403)
        return view(*args, **kwargs)

    return wrapped_view
