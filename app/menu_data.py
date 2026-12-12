"""Menu and category data access for Smart Canteen.

All monetary prices are stored as integer paise (1 INR = 100 paise) in
accordance with PROJECT_DECISIONS.md (ADR-011). In Phase 4, menu queries read
from SQLite while DEFAULT_CATEGORIES and DEFAULT_MENU_ITEMS provide idempotent
seed data during database initialization.
"""

from app.db import get_db

CATEGORY_EMOJIS = {
    "Snacks": "🥟",
    "Meals": "🍛",
    "Beverages": "☕",
    "Desserts": "🍨",
}

ITEM_EMOJIS = {
    "Crispy Samosa (2 pcs)": "🥟",
    "Veg Masala Puff": "🥐",
    "Grilled Cheese Sandwich": "🥪",
    "Masala Dosa": "🫓",
    "Paneer Veg Roll": "🌯",
    "Veg Fried Rice": "🍚",
    "Chole Bhature": "🍛",
    "Cold Coffee": "🥤",
    "Masala Chai": "☕",
    "Fresh Lime Soda": "🍋",
    "Gulab Jamun (2 pcs)": "🍮",
    "Chocolate Brownie": "🍫",
}

DEFAULT_CATEGORIES = [
    {
        "name": "Snacks",
        "description": "Crispy samosas, puffs, sandwiches, and quick evening bites.",
        "is_active": 1,
    },
    {
        "name": "Meals",
        "description": "Filling dosas, fried rice, wraps, and daily campus lunch specials.",
        "is_active": 1,
    },
    {
        "name": "Beverages",
        "description": "Hot masala chai, chilled cold coffee, and refreshing juices.",
        "is_active": 1,
    },
    {
        "name": "Desserts",
        "description": "Sweet treats like gulab jamun, brownies, and ice cream cups.",
        "is_active": 1,
    },
]

DEFAULT_MENU_ITEMS = [
    {
        "category_name": "Snacks",
        "name": "Crispy Samosa (2 pcs)",
        "description": "Freshly fried flaky pastry filled with spiced potatoes and green peas.",
        "price": 2000,
        "is_available": 1,
    },
    {
        "category_name": "Snacks",
        "name": "Veg Masala Puff",
        "description": "Warm puff pastry stuffed with seasoned mixed vegetables.",
        "price": 2250,
        "is_available": 1,
    },
    {
        "category_name": "Snacks",
        "name": "Grilled Cheese Sandwich",
        "description": "Toasted bread layered with melted cheese, tomato, and mint chutney.",
        "price": 4500,
        "is_available": 0,
    },
    {
        "category_name": "Meals",
        "name": "Masala Dosa",
        "description": "Golden crispy dosa stuffed with spiced potato masala, served with sambar and chutney.",
        "price": 4500,
        "is_available": 1,
    },
    {
        "category_name": "Meals",
        "name": "Paneer Veg Roll",
        "description": "Soft paratha wrap loaded with grilled paneer cubes and crunchy veggies.",
        "price": 5500,
        "is_available": 1,
    },
    {
        "category_name": "Meals",
        "name": "Veg Fried Rice",
        "description": "Wok-tossed basmati rice with fresh garden vegetables and mild soy seasoning.",
        "price": 6500,
        "is_available": 1,
    },
    {
        "category_name": "Meals",
        "name": "Chole Bhature",
        "description": "Spiced chickpea curry served with two fluffy fried bhaturas and pickles.",
        "price": 7000,
        "is_available": 0,
    },
    {
        "category_name": "Beverages",
        "name": "Cold Coffee",
        "description": "Rich blended iced coffee topped with light chocolate drizzle.",
        "price": 4000,
        "is_available": 1,
    },
    {
        "category_name": "Beverages",
        "name": "Masala Chai",
        "description": "Aromatic Indian spiced tea brewed fresh between classes.",
        "price": 1500,
        "is_available": 1,
    },
    {
        "category_name": "Beverages",
        "name": "Fresh Lime Soda",
        "description": "Chilled sparkling lemon drink with a refreshing sweet-and-tangy twist.",
        "price": 2500,
        "is_available": 1,
    },
    {
        "category_name": "Desserts",
        "name": "Gulab Jamun (2 pcs)",
        "description": "Warm, soft milk-solid dumplings soaked in cardamom sugar syrup.",
        "price": 3000,
        "is_available": 1,
    },
    {
        "category_name": "Desserts",
        "name": "Chocolate Brownie",
        "description": "Rich fudgy cocoa brownie baked fresh in small batches.",
        "price": 5000,
        "is_available": 0,
    },
]


def format_paise(amount_paise):
    """Convert an integer amount in paise to a formatted Rupee string (e.g. ₹45.00)."""
    paise = max(0, int(amount_paise))
    rupees, rem_paise = divmod(paise, 100)
    return f"₹{rupees}.{rem_paise:02d}"


def _row_to_category(row):
    """Convert a SQLite category row into a template-friendly dictionary."""
    return {
        "id": row["id"],
        "name": row["name"],
        "description": row["description"],
        "is_active": row["is_active"],
        "emoji": CATEGORY_EMOJIS.get(row["name"], "🍽️"),
    }


def _row_to_menu_item(row):
    """Convert a SQLite menu_items + categories join row into a dictionary."""
    category_name = row["category_name"]
    return {
        "id": row["id"],
        "category_id": row["category_id"],
        "category_name": category_name,
        "name": row["name"],
        "description": row["description"],
        "price": row["price"],
        "is_available": row["is_available"],
        "emoji": ITEM_EMOJIS.get(
            row["name"], CATEGORY_EMOJIS.get(category_name, "🍽️")
        ),
    }


def get_active_categories():
    """Return all active food categories from SQLite."""
    rows = get_db().execute(
        """
        SELECT id, name, description, is_active
        FROM categories
        WHERE is_active = 1
        ORDER BY id ASC
        """
    ).fetchall()
    return [_row_to_category(row) for row in rows]


def get_category_by_id(category_id):
    """Return an active category dict by ID from SQLite, or None if not found."""
    row = get_db().execute(
        """
        SELECT id, name, description, is_active
        FROM categories
        WHERE id = ? AND is_active = 1
        """,
        (category_id,),
    ).fetchone()
    return _row_to_category(row) if row is not None else None


def get_menu_items(search_query="", category_id=None):
    """Return menu items from SQLite filtered by keyword search and category ID."""
    sql = """
        SELECT
            m.id,
            m.category_id,
            c.name AS category_name,
            m.name,
            m.description,
            m.price,
            m.is_available
        FROM menu_items m
        JOIN categories c ON c.id = m.category_id
        WHERE c.is_active = 1
    """
    params = []

    if category_id is not None:
        sql += " AND m.category_id = ?"
        params.append(category_id)

    normalized_query = (search_query or "").strip()
    if normalized_query:
        like_pattern = f"%{normalized_query}%"
        sql += " AND (LOWER(m.name) LIKE LOWER(?) OR LOWER(COALESCE(m.description, '')) LIKE LOWER(?))"
        params.extend([like_pattern, like_pattern])

    sql += " ORDER BY m.id ASC"
    rows = get_db().execute(sql, params).fetchall()
    return [_row_to_menu_item(row) for row in rows]


def get_featured_items(limit=6):
    """Return available items from SQLite for the homepage featured food showcase."""
    rows = get_db().execute(
        """
        SELECT
            m.id,
            m.category_id,
            c.name AS category_name,
            m.name,
            m.description,
            m.price,
            m.is_available
        FROM menu_items m
        JOIN categories c ON c.id = m.category_id
        WHERE c.is_active = 1 AND m.is_available = 1
        ORDER BY m.id ASC
        LIMIT ?
        """,
        (limit,),
    ).fetchall()
    return [_row_to_menu_item(row) for row in rows]
