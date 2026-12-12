# System Architecture and Design
## Smart Canteen – Canteen Management and Online Food Ordering System

---

## 1. Architectural Overview

Smart Canteen follows a **3-Tier Client-Server Architecture** running locally on a single machine:

1. **Presentation Layer (Frontend)**:
   - Server-rendered Jinja2 HTML templates styled with CSS and enhanced with vanilla JavaScript (`fetch` for interactive cart/status actions where helpful).
2. **Application Layer (Backend)**:
   - Python **Flask** web server handling routing, input validation, session-based authentication, business rules (cart totals, order ID generation, status transitions), and role-based access control.
3. **Data Layer (Database)**:
   - Local **SQLite** database accessed directly through Python's built-in `sqlite3` module without an ORM, keeping SQL transparent and beginner-friendly.

---

## 2. Planned Project Structure

> **Note (Phase 0)**: Only the `docs/` folder exists right now. The folders below (`app/`, `tests/`, `instance/`, `run.py`) will be created step-by-step in Phases 1–7.

```text
smart-canteen/
├── docs/                       # Phase 0: Project planning & documentation (Current)
│   ├── REQUIREMENTS.md
│   ├── ARCHITECTURE.md
│   ├── IMPLEMENTATION_PLAN.md
│   ├── API_DOCUMENTATION.md
│   ├── TESTING_PLAN.md
│   ├── PROGRESS_TRACKER.md
│   └── PROJECT_DECISIONS.md
├── app/                        # Phases 1–6: Flask application package
│   ├── __init__.py             # Flask app factory & configuration loading
│   ├── config.py               # Environment config (secret key, DB path)
│   ├── db.py                   # sqlite3 connection helpers & schema initializer
│   ├── auth_utils.py           # login_required & admin_required decorators
│   ├── routes/
│   │   ├── main_routes.py      # Homepage & public/student menu browsing
│   │   ├── auth_routes.py      # Register, login, logout
│   │   ├── cart_routes.py      # Session cart & order placement/tracking
│   │   └── admin_routes.py     # Category, menu, order & sales management
│   ├── static/
│   │   ├── css/style.css
│   │   └── js/main.js
│   └── templates/              # Jinja2 HTML templates
├── instance/                   # Created at runtime (Phase 4): smart_canteen.db
├── tests/                      # Phase 7: Python unittest suite
├── requirements.txt            # Phase 1: Flask dependency pin
└── run.py                      # Phase 1: Local development entry point
```

---

## 3. Planned Diagrams

### 3.1 System Architecture Diagram

```mermaid
flowchart TB
    subgraph Client["Presentation Layer (Web Browser)"]
        StudentUI["Student Views (Menu, Cart, Orders)"]
        AdminUI["Admin Views (Dashboard, Menu, Orders, Sales)"]
        Assets["HTML / CSS / Vanilla JS"]
    end

    subgraph Server["Application Layer (Python Flask - Localhost)"]
        Router["Flask Blueprints / Routes"]
        Auth["Session & Role Guards (Werkzeug Hashing)"]
        Logic["Business Logic (Cart, Order ID, Status Rules)"]
        Templates["Jinja2 Template Engine"]
    end

    subgraph Storage["Data Layer (Local File System)"]
        DBHelper["Python sqlite3 Module"]
        SQLite[("SQLite DB: smart_canteen.db")]
    end

    StudentUI --> Router
    AdminUI --> Router
    Assets --> StudentUI
    Assets --> AdminUI
    Router --> Auth
    Auth --> Logic
    Logic --> Templates
    Templates --> Client
    Logic --> DBHelper
    DBHelper --> SQLite
```

---

### 3.2 Use Case Diagram

```mermaid
flowchart LR
    Student(["Student Actor"])
    Admin(["Admin Actor (Canteen Staff)"])

    subgraph System["Smart Canteen System"]
        UC1["Register & Log In"]
        UC2["Browse, Search & Filter Menu"]
        UC3["Manage Cart (Add, Update Qty, View Bill)"]
        UC4["Place Order & Get Order ID"]
        UC5["Track Order Status & View History"]
        UC6["Cancel Placed Order"]
        UC7["Admin Log In"]
        UC8["Manage Food Categories"]
        UC9["Add, Edit, Delete & Toggle Menu Items"]
        UC10["Accept / Reject / Update Order Status"]
        UC11["View Order History & Daily Sales Summary"]
    end

    Student --> UC1
    Student --> UC2
    Student --> UC3
    Student --> UC4
    Student --> UC5
    Student --> UC6

    Admin --> UC7
    Admin --> UC8
    Admin --> UC9
    Admin --> UC10
    Admin --> UC11
```

---

### 3.3 Data Flow Diagram (DFD)

#### Level 0 DFD (Context Diagram)

```mermaid
flowchart LR
    Student(["Student"])
    Admin(["Admin (Canteen Staff)"])
    System(("0.0 Smart Canteen System"))

    Student -- "Registration, Login, Search/Filter, Cart Actions, Order Request" --> System
    System -- "Menu List, Bill Summary, Order ID, Order Status" --> Student

    Admin -- "Admin Login, Menu/Category Updates, Order Status Updates" --> System
    System -- "Incoming Orders, Order History, Daily Sales Summary" --> Admin
```

#### Level 1 DFD

```mermaid
flowchart TB
    Student(["Student"])
    Admin(["Admin"])

    P1(("1.0 User Authentication"))
    P2(("2.0 Menu & Category Management"))
    P3(("3.0 Cart & Order Placement"))
    P4(("4.0 Order Fulfillment & Tracking"))
    P5(("5.0 Daily Sales Reporting"))

    D1[("D1: users")]
    D2[("D2: categories & menu_items")]
    D3[("D3: orders & order_items")]
    S1[("Flask Session Cart")]

    Student -- "Credentials" --> P1
    Admin -- "Credentials" --> P1
    P1 <--> D1

    Admin -- "Create/Edit/Delete Items & Categories" --> P2
    P2 <--> D2
    P2 -- "Available Menu" --> Student

    Student -- "Add/Update Cart" --> P3
    P3 <--> S1
    P3 -- "Verify Prices & Stock" --> D2
    P3 -- "Save New Order" --> D3
    P3 -- "Order ID" --> Student

    Admin -- "Accept/Reject/Update Status" --> P4
    P4 <--> D3
    P4 -- "Live Status & History" --> Student

    D3 -- "Completed Today's Orders" --> P5
    P5 -- "Daily Sales Summary" --> Admin
```

---

### 3.4 Activity Diagram (Student Order & Canteen Fulfillment Workflow)

```mermaid
flowchart TD
    Start(["Start"]) --> Browse["Student browses/searches available menu"]
    Browse --> AuthCheck{"Is Student logged in?"}
    AuthCheck -- "No" --> Login["Student registers or logs in"]
    Login --> AddCart
    AuthCheck -- "Yes" --> AddCart["Add items & adjust quantities in cart"]
    AddCart --> Review["Review cart & total bill"]
    Review --> Place["Click Place Order"]
    Place --> Validate{"Items still available?"}
    Validate -- "No" --> ErrorMsg["Show unavailable item error & return to cart"]
    ErrorMsg --> AddCart
    Validate -- "Yes" --> CreateOrder["Create order (Status: Placed) & generate Order ID"]
    CreateOrder --> StudentCancel{"Student cancels while Placed?"}
    StudentCancel -- "Yes" --> Cancelled["Status: Cancelled"]
    Cancelled --> End(["End"])
    StudentCancel -- "No" --> AdminReview{"Admin reviews order"}
    AdminReview -- "Reject" --> Rejected["Status: Rejected"]
    Rejected --> End
    AdminReview -- "Accept" --> Accepted["Status: Accepted"]
    Accepted --> AdminCancel{"Admin cancels before Preparing?"}
    AdminCancel -- "Yes" --> Cancelled
    AdminCancel -- "No" --> Preparing["Status: Preparing"]
    Preparing --> Ready["Status: Ready for Pickup"]
    Ready --> Counter["Student pays cash at counter & collects food"]
    Counter --> Completed["Admin marks Status: Completed"]
    Completed --> End
```

---

### 3.5 Sequence Diagram (Place Order & Status Update Flow)

```mermaid
sequenceDiagram
    actor Student
    participant Browser
    participant Flask as Flask Backend
    participant SQLite as SQLite (sqlite3)
    actor Admin

    Student->>Browser: Click "Place Order" on /cart
    Browser->>Flask: POST /orders/place
    Flask->>Flask: Verify student session & non-empty cart
    Flask->>SQLite: SELECT id, name, price, is_available FROM menu_items
    SQLite-->>Flask: Current item details
    Flask->>Flask: Validate availability & compute total_amount
    Flask->>SQLite: BEGIN TRANSACTION; INSERT INTO orders & order_items
    SQLite-->>Flask: Saved order_code (e.g. SC-20261209-0001)
    Flask->>Flask: Clear session['cart']
    Flask-->>Browser: Redirect to /orders/SC-20261209-0001
    Browser-->>Student: Display Order ID & status "Placed"

    Admin->>Browser: Open /admin/orders
    Browser->>Flask: GET /admin/orders
    Flask->>SQLite: SELECT incoming orders
    SQLite-->>Flask: Orders list
    Flask-->>Browser: Render incoming orders

    Admin->>Browser: Click "Accept" then update status
    Browser->>Flask: POST /admin/orders/SC-20261209-0001/status
    Flask->>Flask: Validate admin role & allowed status transition
    Flask->>SQLite: UPDATE orders SET status = 'Accepted'
    SQLite-->>Flask: Updated row
    Flask-->>Browser: Confirmation message
```

---

### 3.6 Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    USERS ||--o{ ORDERS : places
    CATEGORIES ||--o{ MENU_ITEMS : contains
    ORDERS ||--|{ ORDER_ITEMS : includes
    MENU_ITEMS ||--o{ ORDER_ITEMS : referenced_in

    USERS {
        int id PK
        string full_name
        string email UK
        string roll_number UK
        string password_hash
        string role
        string created_at
    }

    CATEGORIES {
        int id PK
        string name UK
        string description
        int is_active
        string created_at
    }

    MENU_ITEMS {
        int id PK
        int category_id FK
        string name
        string description
        int price "In paise"
        int is_available
        string created_at
        string updated_at
    }

    ORDERS {
        int id PK
        string order_code UK
        int student_id FK
        int total_amount "In paise"
        string status
        string payment_method
        string notes
        string created_at
        string updated_at
    }

    ORDER_ITEMS {
        int id PK
        int order_id FK
        int menu_item_id FK
        string item_name
        int unit_price "In paise"
        int quantity
        int subtotal "In paise"
    }
```

---

## 4. Database Table Plans (SQLite Schema Design)

> **Important (Phase 0)**: These are planned table definitions only. No database file or tables will be created until Phase 4 (and menu tables in Phase 3/4 as planned). All monetary columns store **integer paise** (`1 INR = 100 paise`, e.g., `2500` = ₹25.00) to prevent floating-point rounding errors.

### 4.1 `users` Table
Stores both Student and Admin accounts.

| Column | Type & Constraints | Purpose |
| :--- | :--- | :--- |
| `id` | `INTEGER PRIMARY KEY AUTOINCREMENT` | Unique internal user ID |
| `full_name` | `TEXT NOT NULL` | Display name of student or staff |
| `email` | `TEXT NOT NULL UNIQUE` | Login identifier |
| `roll_number` | `TEXT UNIQUE` | College roll number (required for students, `NULL` for admin) |
| `password_hash` | `TEXT NOT NULL` | Hashed password via `werkzeug.security` |
| `role` | `TEXT NOT NULL CHECK(role IN ('student', 'admin'))` | Role for access control |
| `created_at` | `TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP` | Account creation timestamp |

### 4.2 `categories` Table
Organizes menu items into logical groups (e.g., Snacks, Beverages, Meals, Desserts).

| Column | Type & Constraints | Purpose |
| :--- | :--- | :--- |
| `id` | `INTEGER PRIMARY KEY AUTOINCREMENT` | Unique category ID |
| `name` | `TEXT NOT NULL UNIQUE` | Category name |
| `description` | `TEXT` | Optional short description |
| `is_active` | `INTEGER NOT NULL DEFAULT 1` | `1` = visible/active, `0` = hidden |
| `created_at` | `TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP` | Creation timestamp |

### 4.3 `menu_items` Table
Stores food items offered by the canteen.

| Column | Type & Constraints | Purpose |
| :--- | :--- | :--- |
| `id` | `INTEGER PRIMARY KEY AUTOINCREMENT` | Unique menu item ID |
| `category_id` | `INTEGER NOT NULL REFERENCES categories(id)` | Parent category |
| `name` | `TEXT NOT NULL` | Food item name |
| `description` | `TEXT` | Short description / ingredients |
| `price` | `INTEGER NOT NULL CHECK(price >= 0)` | Current unit price in paise (e.g., `2500` = ₹25.00) |
| `is_available` | `INTEGER NOT NULL DEFAULT 1` | `1` = in stock, `0` = unavailable |
| `created_at` | `TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP` | Creation timestamp |
| `updated_at` | `TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP` | Last modification timestamp |

### 4.4 `orders` Table
Stores each placed order header and status.

| Column | Type & Constraints | Purpose |
| :--- | :--- | :--- |
| `id` | `INTEGER PRIMARY KEY AUTOINCREMENT` | Internal numeric order key |
| `order_code` | `TEXT NOT NULL UNIQUE` | Public Order ID (`SC-YYYYMMDD-XXXX`) |
| `student_id` | `INTEGER NOT NULL REFERENCES users(id)` | Student who placed the order |
| `total_amount` | `INTEGER NOT NULL CHECK(total_amount >= 0)` | Server-calculated total bill in paise |
| `status` | `TEXT NOT NULL DEFAULT 'Placed' CHECK(status IN ('Placed','Accepted','Preparing','Ready for Pickup','Completed','Rejected','Cancelled'))` | Current workflow status |
| `payment_method` | `TEXT NOT NULL DEFAULT 'Cash at Counter'` | Payment mode |
| `notes` | `TEXT` | Optional student note or rejection/cancel reason |
| `created_at` | `TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP` | Placement timestamp |
| `updated_at` | `TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP` | Last status update timestamp |

### 4.5 `order_items` Table
Stores line items for each order, preserving price and item name snapshots even if the menu changes later.

| Column | Type & Constraints | Purpose |
| :--- | :--- | :--- |
| `id` | `INTEGER PRIMARY KEY AUTOINCREMENT` | Unique line-item ID |
| `order_id` | `INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE` | Parent order |
| `menu_item_id` | `INTEGER REFERENCES menu_items(id) ON DELETE SET NULL` | Reference to catalog item |
| `item_name` | `TEXT NOT NULL` | Snapshot of item name at order time |
| `unit_price` | `INTEGER NOT NULL CHECK(unit_price >= 0)` | Snapshot of unit price in paise at order time |
| `quantity` | `INTEGER NOT NULL CHECK(quantity > 0)` | Ordered quantity |
| `subtotal` | `INTEGER NOT NULL CHECK(subtotal >= 0)` | `unit_price * quantity` in paise |

### 4.6 Secure Default Admin Initialization
- During database initialization (Phase 4), the default Admin account is created securely if no admin exists yet.
- The initial Admin password must be supplied via an environment variable (e.g., `SMART_CANTEEN_ADMIN_PASSWORD`) or entered interactively during CLI setup, and immediately hashed using `werkzeug.security.generate_password_hash` before saving to `users`.
- No real Admin password may ever be hardcoded in source code or committed to the repository.

---

## 5. Order Status State Transitions

| Current Status | Allowed Next Statuses | Actor Allowed |
| :--- | :--- | :--- |
| `Placed` | `Accepted`, `Rejected` | Admin |
| `Placed` | `Cancelled` | Student (owner) or Admin |
| `Accepted` | `Preparing`, `Cancelled` | Admin *(only before preparation begins)* |
| `Preparing` | `Ready for Pickup` | Admin *(cancellation no longer allowed)* |
| `Ready for Pickup` | `Completed` | Admin *(cancellation no longer allowed)* |
| `Completed` | *(Terminal — no changes)* | — |
| `Rejected` | *(Terminal — no changes)* | — |
| `Cancelled` | *(Terminal — no changes)* | — |

> **Cancellation Rule**: Students can cancel an order only while its status is `Placed`. Admin can cancel a `Placed` order or an `Accepted` order before preparation begins, but cannot cancel an order once it reaches `Preparing` or later.
