"""Main routes for Smart Canteen (homepage, public menu browsing, and health check)."""

from flask import Blueprint, jsonify, render_template, request

from app.menu_data import (
    get_active_categories,
    get_category_by_id,
    get_featured_items,
    get_menu_items,
)

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def home():
    """Render the Smart Canteen homepage."""
    return render_template(
        "index.html",
        categories=get_active_categories(),
        featured_items=get_featured_items(limit=6),
    )


@main_bp.route("/menu")
def menu():
    """Render the public food menu with keyword search and category filtering."""
    search_query = request.args.get("q", "", type=str).strip()
    raw_category_id = request.args.get("category_id", "").strip()

    selected_category_id = None
    selected_category = None
    if raw_category_id.isdigit():
        candidate_id = int(raw_category_id)
        selected_category = get_category_by_id(candidate_id)
        if selected_category is not None:
            selected_category_id = candidate_id

    categories = get_active_categories()
    items = get_menu_items(
        search_query=search_query,
        category_id=selected_category_id,
    )

    return render_template(
        "menu.html",
        categories=categories,
        items=items,
        search_query=search_query,
        selected_category_id=selected_category_id,
        selected_category=selected_category,
    )


@main_bp.route("/health")
def health_check():
    """Simple health-check route returning JSON status."""
    return jsonify(
        {
            "status": "ok",
            "app": "Smart Canteen",
            "phase": 4,
        }
    )
