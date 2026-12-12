"""SQLite database connection, schema initialization, and seeding for Smart Canteen."""

import getpass
import os
import sqlite3

from flask import current_app, g
from werkzeug.security import generate_password_hash

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    roll_number TEXT UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('student', 'admin')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    description TEXT,
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS menu_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id INTEGER NOT NULL REFERENCES categories(id),
    name TEXT NOT NULL,
    description TEXT,
    price INTEGER NOT NULL CHECK(price >= 0),
    is_available INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_code TEXT NOT NULL UNIQUE,
    student_id INTEGER NOT NULL REFERENCES users(id),
    total_amount INTEGER NOT NULL CHECK(total_amount >= 0),
    status TEXT NOT NULL DEFAULT 'Placed' CHECK(
        status IN (
            'Placed',
            'Accepted',
            'Preparing',
            'Ready for Pickup',
            'Completed',
            'Rejected',
            'Cancelled'
        )
    ),
    payment_method TEXT NOT NULL DEFAULT 'Cash at Counter',
    notes TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    menu_item_id INTEGER REFERENCES menu_items(id) ON DELETE SET NULL,
    item_name TEXT NOT NULL,
    unit_price INTEGER NOT NULL CHECK(unit_price >= 0),
    quantity INTEGER NOT NULL CHECK(quantity > 0),
    subtotal INTEGER NOT NULL CHECK(subtotal >= 0)
);
"""


def create_connection(db_path):
    """Open a SQLite connection with Row factory and foreign keys enabled."""
    db_dir = os.path.dirname(db_path)
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)
    conn = sqlite3.connect(db_path, timeout=10.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def get_db():
    """Return the request-scoped SQLite connection, creating it if needed."""
    if "db" not in g:
        g.db = create_connection(current_app.config["DATABASE_PATH"])
    return g.db


def close_db(exception=None):
    """Close the request-scoped SQLite connection at the end of a request."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def seed_menu_data(conn):
    """Insert default categories and sample menu items without duplicating rows."""
    from app.menu_data import DEFAULT_CATEGORIES, DEFAULT_MENU_ITEMS

    for category in DEFAULT_CATEGORIES:
        conn.execute(
            """
            INSERT OR IGNORE INTO categories (name, description, is_active)
            VALUES (?, ?, ?)
            """,
            (category["name"], category["description"], category["is_active"]),
        )

    category_rows = conn.execute("SELECT id, name FROM categories").fetchall()
    category_id_by_name = {row["name"]: row["id"] for row in category_rows}

    for item in DEFAULT_MENU_ITEMS:
        category_id = category_id_by_name.get(item["category_name"])
        if category_id is None:
            continue

        existing = conn.execute(
            "SELECT id FROM menu_items WHERE name = ? AND category_id = ?",
            (item["name"], category_id),
        ).fetchone()
        if existing is None:
            conn.execute(
                """
                INSERT INTO menu_items (category_id, name, description, price, is_available)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    category_id,
                    item["name"],
                    item["description"],
                    item["price"],
                    item["is_available"],
                ),
            )


def ensure_admin_account(
    conn,
    admin_password=None,
    admin_email=None,
    admin_name=None,
    interactive=False,
):
    """Create the default Admin account securely if no admin account exists yet.

    Reads credentials from parameters, environment variables
    (SMART_CANTEEN_ADMIN_EMAIL / SMART_CANTEEN_ADMIN_PASSWORD), or an
    interactive CLI prompt when interactive=True. Never hardcodes a real password.
    """
    existing_admin = conn.execute(
        "SELECT id FROM users WHERE role = 'admin' LIMIT 1"
    ).fetchone()
    if existing_admin is not None:
        return False

    email = (
        admin_email
        or os.environ.get("SMART_CANTEEN_ADMIN_EMAIL")
        or "admin@canteen.local"
    ).strip().lower()
    full_name = (
        admin_name
        or os.environ.get("SMART_CANTEEN_ADMIN_NAME")
        or "Canteen Admin"
    ).strip()
    password = admin_password or os.environ.get("SMART_CANTEEN_ADMIN_PASSWORD")

    if not password and interactive:
        print(f"Creating default Admin account for: {email}")
        while True:
            entered = getpass.getpass("Enter initial Admin password (min 6 chars): ")
            if len(entered) < 6:
                print("Password must be at least 6 characters long.")
                continue
            confirmed = getpass.getpass("Confirm initial Admin password: ")
            if entered != confirmed:
                print("Passwords do not match. Please try again.")
                continue
            password = entered
            break

    if not password:
        return False

    password_hash = generate_password_hash(password)
    conn.execute(
        """
        INSERT INTO users (full_name, email, roll_number, password_hash, role)
        VALUES (?, ?, NULL, ?, 'admin')
        """,
        (full_name, email, password_hash),
    )
    return True


def init_db(
    db_path=None,
    admin_password=None,
    admin_email=None,
    admin_name=None,
    interactive=False,
):
    """Initialize SQLite schema, seed sample menu data, and optionally create Admin."""
    target_path = db_path or current_app.config["DATABASE_PATH"]
    conn = create_connection(target_path)
    try:
        conn.executescript(SCHEMA_SQL)
        seed_menu_data(conn)
        admin_created = ensure_admin_account(
            conn,
            admin_password=admin_password,
            admin_email=admin_email,
            admin_name=admin_name,
            interactive=interactive,
        )
        conn.commit()
        return admin_created
    finally:
        conn.close()


def init_app(app):
    """Register database teardown hook and CLI initialization command."""
    app.teardown_appcontext(close_db)

    @app.cli.command("init-db")
    def init_db_command():
        """Initialize the SQLite database and securely configure the Admin account."""
        admin_created = init_db(interactive=True)
        print("Initialized SQLite database and seeded menu data.")
        if admin_created:
            print("Default Admin account is ready.")
        else:
            print("Admin account already exists or password was not supplied.")


if __name__ == "__main__":
    from app import create_app

    flask_app = create_app()
    with flask_app.app_context():
        created = init_db(interactive=True)
        print("Database initialized at:", flask_app.config["DATABASE_PATH"])
        if created:
            print("Default Admin account created.")
        else:
            print("Admin account already exists.")
