"""Admin routes for Smart Canteen (Phase 4 role-protected portal placeholder)."""

from flask import Blueprint, g, render_template

from app.auth_utils import admin_required

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/dashboard")
@admin_required
def dashboard():
    """Role-protected Admin portal placeholder (full features built in Phase 6)."""
    return render_template("admin/dashboard.html", admin_user=g.current_user)
