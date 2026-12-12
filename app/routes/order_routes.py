
"""Order placement and order history routes for Smart Canteen."""

import secrets
import sqlite3

from flask import Blueprint, flash, g, redirect, render_template, session, url_for

from app.auth_utils import login_required
from app.db import get_db

order_bp = Blueprint("orders", __name__, url_prefix="/orders")


def _student_required():
    """Allow ordering only for Student accounts."""
    if g.current_user["role"] != "student":
        flash("Only Student accounts can place food orders.", "error")
        return False
    return True


@order_bp.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    """Review the cart and place an order."""
    if not _student_required():
        return redirect(url_for("main.menu"))

    cart = session.get("cart", {})
    if not cart:
        flash("Your cart is empty.", "info")
        return redirect(url_for("cart.view_cart"))

    db = get_db()
    items = []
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
            flash("An item in your cart is unavailable. Please review your cart.", "error")
            return redirect(url_for("cart.view_cart"))

        quantity = int(quantity)
        subtotal = item["price"] * quantity
        total += subtotal
        items.append({
            "id": item["id"],
            "name": item["name"],
            "price": item["price"],
            "quantity": quantity,
            "subtotal": subtotal,
        })

    if not items:
        flash("Your cart has no available items.", "error")
        return redirect(url_for("cart.view_cart"))

    if not db.execute(
        "SELECT id FROM users WHERE id = ? AND role = 'student'",
        (g.current_user["id"],),
    ).fetchone():
        flash("Student account not found.", "error")
        return redirect(url_for("main.menu"))

    if not _is_post_request():
        return render_template("checkout.html", items=items, total=total)

    notes = __import__("flask").request.form.get("notes", "").strip()[:500]
    order_code = "SC-" + secrets.token_hex(4).upper()

    try:
        cursor = db.execute(
            """
            INSERT INTO orders
                (order_code, student_id, total_amount, status, payment_method, notes)
            VALUES (?, ?, ?, 'Placed', 'Cash at Counter', ?)
            """,
            (order_code, g.current_user["id"], total, notes),
        )
        order_id = cursor.lastrowid

        for item in items:
            db.execute(
                """
                INSERT INTO order_items
                    (order_id, menu_item_id, item_name, unit_price, quantity, subtotal)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    order_id,
                    item["id"],
                    item["name"],
                    item["price"],
                    item["quantity"],
                    item["subtotal"],
                ),
            )

        db.commit()
    except sqlite3.Error:
        db.rollback()
        flash("We couldn't place your order. Please try again.", "error")
        return redirect(url_for("cart.view_cart"))

    session.pop("cart", None)
    flash("Your order has been placed successfully!", "success")
    return redirect(url_for("orders.confirmation", order_id=order_id))


def _is_post_request():
    from flask import request
    return request.method == "POST"


@order_bp.route("/<int:order_id>/confirmation")
@login_required
def confirmation(order_id):
    """Show an order confirmation belonging to the logged-in Student."""
    order = get_db().execute(
        """
        SELECT id, order_code, total_amount, status, payment_method, notes, created_at
        FROM orders
        WHERE id = ? AND student_id = ?
        """,
        (order_id, g.current_user["id"]),
    ).fetchone()

    if order is None:
        return "Order not found.", 404

    items = get_db().execute(
        """
        SELECT item_name, unit_price, quantity, subtotal
        FROM order_items
        WHERE order_id = ?
        """,
        (order_id,),
    ).fetchall()

    return render_template("order_confirmation.html", order=order, items=items)


@order_bp.route("/")
@login_required
def history():
    """Show the logged-in Student's order history."""
    if not _student_required():
        return redirect(url_for("main.menu"))

    orders = get_db().execute(
        """
        SELECT id, order_code, total_amount, status, created_at
        FROM orders
        WHERE student_id = ?
        ORDER BY created_at DESC, id DESC
        """,
        (g.current_user["id"],),
    ).fetchall()

    return render_template("order_history.html", orders=orders)
