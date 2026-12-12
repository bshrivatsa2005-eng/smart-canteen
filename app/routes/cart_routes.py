
"""Shopping cart routes for Smart Canteen."""

from flask import Blueprint, flash, redirect, render_template, session, url_for

from app.auth_utils import login_required
from app.db import get_db

cart_bp = Blueprint("cart", __name__, url_prefix="/cart")


def _get_cart():
    """Return the current student's cart from the session."""
    return session.get("cart", {})


@cart_bp.route("/")
@login_required
def view_cart():
    """Display cart items and calculate the total."""
    cart = _get_cart()
    db = get_db()
    cart_items = []
    total = 0

    for item_id, quantity in cart.items():
        item = db.execute(
            """
            SELECT id, name, price, is_available
            FROM menu_items
            WHERE id = ? AND is_available = 1
            """,
            (int(item_id),),
        ).fetchone()

        if item is None:
            continue

        subtotal = item["price"] * quantity
        total += subtotal

        cart_items.append({
            "id": item["id"],
            "name": item["name"],
            "price": item["price"],
            "quantity": quantity,
            "subtotal": subtotal,
        })

    return render_template(
        "cart.html",
        cart_items=cart_items,
        total=total,
    )


@cart_bp.route("/add/<int:item_id>", methods=["POST"])
@login_required
def add_to_cart(item_id):
    """Add one available menu item to the cart."""
    db = get_db()
    item = db.execute(
        "SELECT id, is_available FROM menu_items WHERE id = ?",
        (item_id,),
    ).fetchone()

    if item is None or not item["is_available"]:
        flash("This food item is currently unavailable.", "error")
        return redirect(url_for("main.menu"))

    cart = _get_cart()
    cart[str(item_id)] = int(cart.get(str(item_id), 0)) + 1
    session["cart"] = cart

    flash("Item added to your cart.", "success")
    return redirect(url_for("cart.view_cart"))


@cart_bp.route("/update/<int:item_id>", methods=["POST"])
@login_required
def update_quantity(item_id):
    """Update the quantity of a cart item."""
    from flask import request

    quantity = request.form.get("quantity", type=int)
    cart = _get_cart()

    if str(item_id) not in cart:
        flash("Item not found in your cart.", "error")
    elif quantity is None or quantity < 1:
        flash("Please enter a quantity of at least 1.", "error")
    elif quantity > 99:
        flash("Maximum quantity is 99.", "error")
    else:
        cart[str(item_id)] = quantity
        session["cart"] = cart
        flash("Cart updated.", "success")

    return redirect(url_for("cart.view_cart"))


@cart_bp.route("/remove/<int:item_id>", methods=["POST"])
@login_required
def remove_from_cart(item_id):
    """Remove an item from the cart."""
    cart = _get_cart()
    cart.pop(str(item_id), None)
    session["cart"] = cart

    flash("Item removed from your cart.", "info")
    return redirect(url_for("cart.view_cart"))
