# Phase-by-Phase Implementation Plan
## Smart Canteen – Canteen Management and Online Food Ordering System

This roadmap breaks development into **9 structured phases (Phase 0 to Phase 8)** so each feature is built, verified, and understood step by step.

---

## Phase Overview

| Phase | Title | Core Goal | Key Deliverables |
| :--- | :--- | :--- | :--- |
| **Phase 0** | Project planning and documentation | Define requirements, design, diagrams, API, and test plans | `docs/*.md` (Current Phase) |
| **Phase 1** | Project setup and Flask configuration | Set up virtual environment, Flask app factory, config, and entry point | `requirements.txt`, `run.py`, `app/__init__.py`, `app/config.py` |
| **Phase 2** | Frontend homepage and navigation | Create shared layout, navigation bar, styling, and homepage | `base.html`, `index.html`, `style.css`, `main.js` |
| **Phase 3** | Food menu and category management | Build menu display, search/filter UI, and category/item management views | `menu.html`, `admin/menu.html`, `admin/categories.html` |
| **Phase 4** | Student and admin authentication with SQLite | Set up SQLite schema, password hashing, sessions, and role guards | `app/db.py`, `auth_routes.py`, `auth_utils.py`, `smart_canteen.db` |
| **Phase 5** | Cart and online order placement | Implement session cart, bill calculation, Order IDs, and student order tracking | `cart_routes.py`, `cart.html`, `orders.html`, `order_detail.html` |
| **Phase 6** | Admin dashboard and order management | Build incoming order queue, status workflow transitions, and daily sales summary | `admin_routes.py`, `admin/dashboard.html`, `admin/orders.html` |
| **Phase 7** | Testing, bug fixing, and optimization | Write and run `unittest` suite, fix edge cases, polish UI/UX and queries | `tests/test_*.py`, bug fixes, query/UX improvements |
| **Phase 8** | Final documentation and project demonstration | Update docs with final screenshots/results and prepare viva/demo script | Updated `docs/`, demo checklist, sample test data |

---

## Detailed Phase Breakdown

### Phase 0: Project Planning and Documentation *(Current Phase)*
- **Tasks**:
  - Create `docs/` directory with all 7 planning documents.
  - Define functional/non-functional requirements, database schema plans, system diagrams, route/API contracts, test strategy, and architectural decisions.
- **Exit Criteria**: All 7 documents reviewed and consistent; zero application code or database files created yet.

### Phase 1: Project Setup and Flask Configuration
- **Tasks**:
  - Create Python virtual environment (`python -m venv venv`) on Windows and install `Flask` (`pip install Flask`).
  - Freeze dependencies into `requirements.txt` (Flask only).
  - Create `app/config.py` (`SECRET_KEY`, `DATABASE_PATH`, `DEBUG`) and `app/__init__.py` (`create_app()` factory).
  - Create `run.py` and a basic health/home test route returning a placeholder response to confirm Flask starts locally on `http://127.0.0.1:5000`.
- **Exit Criteria**: Local Flask server starts cleanly with zero import or configuration errors.

### Phase 2: Frontend Homepage and Navigation
- **Tasks**:
  - Create `app/templates/base.html` with a responsive top navbar (Home, Menu, Cart, My Orders, Login/Register, Admin Dashboard links shown conditionally by role) and flash message banner area.
  - Create `app/templates/index.html` introducing Smart Canteen, canteen hours, cash-at-counter notice, and quick links to browse the menu.
  - Create `app/static/css/style.css` (clean card grid, form styles, status badges) and `app/static/js/main.js` (navbar mobile toggle, alert dismissal).
  - Register `app/routes/main_routes.py` for `GET /`.
- **Exit Criteria**: Homepage and shared navigation render properly on desktop and mobile widths.

### Phase 3: Food Menu and Category Management
- **Tasks**:
  - Build `GET /menu` with search input (`?q=`) and category filter (`?category_id=`) showing item name, price, description, category, and availability badge.
  - Build Admin menu and category management templates (`admin/categories.html`, `admin/menu.html`) and routes (`GET/POST /admin/categories`, `POST /admin/menu/add`, `POST /admin/menu/<id>/edit`, `POST /admin/menu/<id>/availability`, `POST /admin/menu/<id>/delete`).
  - Use a clean data access layer (initially seeded/structured data ready to plug straight into SQLite in Phase 4 so menu features can be tested visually before auth/DB wiring).
- **Exit Criteria**: Menu browsing, search, category filtering, and admin item/category forms work end-to-end.

### Phase 4: Student and Admin Authentication with SQLite
- **Tasks**:
  - Create `app/db.py` with `get_db()`, `close_db()`, `init_db()`, and `PRAGMA foreign_keys = ON`.
  - Define and create all 5 SQLite tables (`users`, `categories`, `menu_items`, `orders`, `order_items`) in `instance/smart_canteen.db`, storing money columns in integer paise.
  - Create the default Admin account securely during initialization (reading the password from an environment variable or interactive CLI prompt and hashing it—no real password hardcoded in source code) and seed initial sample food categories/items.
  - Connect Phase 3 menu/category routes to SQLite `categories` and `menu_items` tables.
  - Build `app/routes/auth_routes.py` (`GET/POST /register`, `GET/POST /login`, `POST /logout`) using `werkzeug.security` password hashing and Flask `session`.
  - Create `app/auth_utils.py` with `login_required` and `admin_required` decorators, and protect `/admin/*` routes.
- **Exit Criteria**: Students can register/log in, Admin can log in, unauthorized `/admin/*` access is blocked, and menu data persists in SQLite.

### Phase 5: Cart and Online Order Placement
- **Tasks**:
  - Implement session cart (`session['cart']`) in `app/routes/cart_routes.py`:
    - `POST /cart/add` (reject unavailable items)
    - `POST /cart/update` (increase/decrease quantity; remove at `0`)
    - `POST /cart/remove`
    - `GET /cart` (display line items, subtotals, total bill formatted from integer paise, and "Cash at Counter" confirmation)
  - Implement `POST /orders/place`:
    - Re-fetch prices and `is_available` from SQLite inside a transaction.
    - Generate unique `order_code` (`SC-YYYYMMDD-XXXX`).
    - Insert into `orders` (`status = 'Placed'`) and `order_items` (name/paise-price snapshot), then clear `session['cart']`.
  - Implement `GET /orders`, `GET /orders/<order_code>`, and `POST /orders/<order_code>/cancel` (allowed only when `status == 'Placed'`).
  - Add light JavaScript in `main.js` for smooth cart quantity updates / status refresh.
- **Exit Criteria**: Logged-in student can build a cart, place an order, receive an Order ID, track status, cancel a `Placed` order, and view past orders.

### Phase 6: Admin Dashboard and Order Management
- **Tasks**:
  - Implement `app/routes/admin_routes.py`:
    - `GET /admin/dashboard`: Show counts of incoming orders by status and today's sales summary (total orders today, completed count, completed cash revenue in Rupees from paise totals, status breakdown).
    - `GET /admin/orders`: Filterable list of incoming orders (`Placed`, `Accepted`, `Preparing`, `Ready for Pickup`) and order history (`Completed`, `Rejected`, `Cancelled`).
    - `POST /admin/orders/<order_code>/status`: Enforce valid server-side transition map (`Placed` -> `Accepted`/`Rejected`/`Cancelled`, `Accepted` -> `Preparing`/`Cancelled` before preparation begins, `Preparing` -> `Ready for Pickup`, `Ready for Pickup` -> `Completed`; no cancellation once `Preparing`).
- **Exit Criteria**: Admin can review incoming orders, move orders through the full fulfillment lifecycle, reject invalid transitions, and view accurate daily sales totals.

### Phase 7: Testing, Bug Fixing, and Optimization
- **Tasks**:
  - Implement automated `unittest` suite in `tests/` following `TESTING_PLAN.md` using isolated temporary SQLite databases.
  - Execute manual end-to-end walkthroughs for both Student and Admin journeys.
  - Fix any discovered bugs, improve error handling (404/403/500 friendly pages), and verify SQL query efficiency and input validation.
- **Exit Criteria**: All automated `unittest` cases pass with 0 failures/errors; manual checklist 100% verified.

### Phase 8: Final Documentation and Project Demonstration
- **Tasks**:
  - Update `PROGRESS_TRACKER.md` and `README.md` (setup & run instructions for Windows, including setting the Admin password securely during initialization).
  - Prepare local seed script for menu items and step-by-step live demo walkthrough for college Software Engineering evaluation (without committing real passwords).
- **Exit Criteria**: Project is presentation-ready with complete, accurate documentation.
