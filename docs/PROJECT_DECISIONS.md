# Project Architecture & Design Decisions
## Smart Canteen – Canteen Management and Online Food Ordering System

This document logs the major technical and design decisions made in **Phase 0** so the project stays simple, consistent, beginner-friendly, and 100% free/local.

---

## Decision Log

### ADR-001: Local Python Flask + Jinja2 Stack
- **Decision**: Use Python Flask with Jinja2 templates, vanilla CSS, and vanilla JavaScript.
- **Rationale**: Flask is lightweight, well-documented for beginners, requires minimal boilerplate, and runs locally without extra build tools (no Node.js/npm required).
- **Trade-off**: Server-rendered templates mean full page loads for some actions, supplemented by small JavaScript enhancements where helpful.

### ADR-002: Direct `sqlite3` Instead of an ORM (SQLAlchemy)
- **Decision**: Use Python's built-in `sqlite3` module with explicit parameterized SQL queries.
- **Rationale**: Keeps external dependencies minimal (only Flask), teaches real SQL fundamentals for a college Software Engineering course, and avoids ORM configuration overhead.
- **Trade-off**: Schema definitions and queries must be written manually in a clean `db.py` helper module.

### ADR-003: Session-Based Authentication with Werkzeug Password Hashing
- **Decision**: Use Flask's built-in signed `session` cookies and `werkzeug.security` (`generate_password_hash` / `check_password_hash`), which ships with Flask.
- **Rationale**: Secure by default, requires zero extra packages, and directly satisfies authentication and password hashing requirements.
- **Constraint**: `SECRET_KEY` will be loaded from environment variables with a local development fallback in `config.py`.

### ADR-004: Store Shopping Cart in Flask Session
- **Decision**: Store the active student shopping cart in `session['cart']` as a dictionary mapping `menu_item_id` (as string) to `quantity`, rather than in a database `cart_items` table.
- **Rationale**: Simpler for a beginner project, avoids cleaning up abandoned cart records in SQLite, and automatically clears on logout or order completion.
- **Safeguard**: On order placement, item availability and prices are always fetched fresh from SQLite `menu_items` on the server.

### ADR-005: Snapshot Item Name and Price in `order_items`
- **Decision**: Store `item_name` and `unit_price` inside `order_items` at the moment an order is placed, and use `ON DELETE SET NULL` for `menu_item_id`.
- **Rationale**: If an Admin later changes the price of "Masala Dosa" or deletes an old item, historical student receipts and the Admin daily sales summary remain accurate.

### ADR-006: Cash at Canteen Counter Only
- **Decision**: Hardcode payment method as `Cash at Counter` with no online payment gateway.
- **Rationale**: Matches project cost requirements (no paid APIs or billing services) and realistic local college canteen counter pickup workflow.

### ADR-007: Human-Readable Order ID (`SC-YYYYMMDD-XXXX`)
- **Decision**: Generate a unique readable `order_code` (e.g., `SC-20261209-0001`) alongside the numeric primary key `id`.
- **Rationale**: Easy for students to read aloud at the canteen counter and easy for canteen staff to verify against their screen.

### ADR-008: Strict Server-Side Order Status Transition Map
- **Decision**: Enforce allowed status transitions in backend logic using an explicit dictionary/mapping rather than allowing arbitrary status edits. Students may cancel only while `Placed`; Admin may cancel `Placed` or `Accepted` orders before preparation begins, and cancellation is blocked once an order reaches `Preparing`.
- **Rationale**: Prevents accidental invalid transitions (e.g., marking a `Rejected` order as `Completed` or cancelling food already being prepared) and simplifies testing in Phase 7.

### ADR-009: `unittest` for Automated Testing
- **Decision**: Use Python's built-in `unittest` module with Flask's `app.test_client()`.
- **Rationale**: Built into Python (zero extra setup/dependencies) and directly required by the project specification.

### ADR-010: Single Unified Login Endpoint with Role-Based Redirect
- **Decision**: Provide one primary `/login` page (plus an optional `/admin/login` alias pointing to the same login view) that checks `users.role` in SQLite and redirects Students to `/menu` and Admin to `/admin/dashboard`.
- **Rationale**: Avoids duplicated authentication logic while keeping navigation intuitive for both roles.

### ADR-011: Store Monetary Values as Integer Paise
- **Decision**: Store all currency values (`menu_items.price`, `orders.total_amount`, `order_items.unit_price`, `order_items.subtotal`) in SQLite as `INTEGER` values representing paise (`1 INR = 100 paise`), formatting them as Rupees (`₹`) in templates.
- **Rationale**: Eliminates binary floating-point rounding inaccuracies (`0.1 + 0.2 != 0.3`) in order totals and daily sales summaries.

### ADR-012: Secure Default Admin Initialization Without Hardcoded Passwords
- **Decision**: Create the default Admin account during database initialization (Phase 4) by reading credentials from environment variables (e.g., `SMART_CANTEEN_ADMIN_PASSWORD`) or prompting interactively on the CLI, and immediately hashing with `werkzeug.security`.
- **Rationale**: Avoids committing or hardcoding any real Admin password in source code while keeping local setup straightforward.
