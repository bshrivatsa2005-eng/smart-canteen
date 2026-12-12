# Software Requirements Specification (SRS)
## Smart Canteen – Canteen Management and Online Food Ordering System

---

## 1. Introduction

### 1.1 Purpose
This document defines the functional and non-functional requirements for **Smart Canteen**, a local web-based canteen management and online food ordering system designed as a college Software Engineering project. It serves as the baseline reference for system design, implementation, and testing across Phases 1–8.

### 1.2 Project Scope
Smart Canteen digitizes the food ordering workflow of a college canteen:
- **Students** can register, log in, browse the canteen menu, search and filter items, manage a shopping cart, place orders online, receive an Order ID, track order status, and view past orders.
- **Admin (Canteen Staff)** can log in, manage food categories and menu items, update item availability, view incoming orders, accept or reject orders, update order preparation/pickup statuses, view order history, and review a simple daily sales summary.
- **Payment Model**: All orders are paid in **cash at the canteen counter** upon collection. No online payment gateway or paid third-party service is used.
- **Deployment Model**: Runs completely locally on a Windows computer using free and open-source technologies.

### 1.3 User Roles
| Role | Identifier in DB | Description |
| :--- | :--- | :--- |
| **Student** | `student` | Registered student who browses food items, places orders, and collects food at the counter. |
| **Admin** | `admin` | Canteen staff member who manages the menu, categories, incoming orders, and daily sales summary. |

### 1.4 Order Lifecycle Statuses
Every order uses one of the following seven predefined statuses:
1. `Placed` — Order submitted by the student and waiting for canteen staff review.
2. `Accepted` — Order approved by canteen staff for preparation.
3. `Preparing` — Canteen staff is actively preparing the food.
4. `Ready for Pickup` — Food is ready for collection at the canteen counter.
5. `Completed` — Student has paid cash and collected the order.
6. `Rejected` — Order declined by canteen staff (e.g., item out of stock or canteen closing).
7. `Cancelled` — Order cancelled before preparation (e.g., cancelled by student while `Placed`, or cancelled by admin).

---

## 2. Functional Requirements

### 2.1 Authentication & Account Management
- **FR-AUTH-01**: Students must be able to register a new account using full name, email address, college roll number, and password.
- **FR-AUTH-02**: The system must reject duplicate email addresses or duplicate roll numbers during registration with a clear error message.
- **FR-AUTH-03**: Passwords must be stored as cryptographic hashes (never in plain text).
- **FR-AUTH-04**: Both Students and Admin must be able to log in using email and password, establishing an authenticated Flask session.
- **FR-AUTH-05**: Users must be able to log out, clearing their active session.
- **FR-AUTH-06**: Role-based access control must prevent unauthenticated users or students from accessing `/admin/*` routes, and prevent unauthenticated users from placing or viewing orders.

### 2.2 Menu Browsing, Search, and Filtering (Student & Public)
- **FR-MENU-01**: Users must be able to browse food items organized with category information.
- **FR-MENU-02**: Each food item display must show item name, price, description, category, and current availability (`Available` / `Unavailable`).
- **FR-MENU-03**: Users must be able to search food items by keyword (matching name or description).
- **FR-MENU-04**: Users must be able to filter food items by category.
- **FR-MENU-05**: Unavailable items must be clearly marked and cannot be added to the cart or ordered.

### 2.3 Shopping Cart & Order Placement (Student)
- **FR-CART-01**: Logged-in students must be able to add available food items to their cart.
- **FR-CART-02**: Students must be able to increase or decrease item quantities in the cart, or remove items completely.
- **FR-CART-03**: If an item quantity is reduced to `0`, the item must be removed from the cart.
- **FR-CART-04**: The cart page must display item unit prices, line subtotals, and the total bill amount.
- **FR-ORD-01**: Students must be able to place an order from a non-empty cart.
- **FR-ORD-02**: On order placement, the server must re-verify item existence, item availability, and current item prices from SQLite before saving the order.
- **FR-ORD-03**: Upon successful placement, the system must generate a unique human-readable Order ID (format: `SC-YYYYMMDD-XXXX`, e.g., `SC-20261209-0001`), set initial status to `Placed`, set payment method to `Cash at Counter`, and clear the cart.
- **FR-ORD-04**: Students must be able to track the current status of any of their orders and view their previous order history.
- **FR-ORD-05**: Students must be able to cancel an order only while its status is still `Placed`.

### 2.4 Menu & Category Management (Admin)
- **FR-ADM-CAT-01**: Admin must be able to create new food categories (e.g., Snacks, Beverages, Meals).
- **FR-ADM-CAT-02**: Admin must be able to edit category names/descriptions and activate or deactivate categories.
- **FR-ADM-MENU-01**: Admin must be able to add new food items with name, category, price, description, and availability status.
- **FR-ADM-MENU-02**: Admin must be able to edit existing food items (name, category, price, description).
- **FR-ADM-MENU-03**: Admin must be able to toggle an item's availability (`Available` / `Unavailable`) quickly.
- **FR-ADM-MENU-04**: Admin must be able to delete food items that are no longer needed (preserving historical order records via item snapshots in `order_items`).

### 2.5 Order Management & Daily Sales Summary (Admin)
- **FR-ADM-ORD-01**: Admin must be able to view all incoming orders (e.g., `Placed`, `Accepted`, `Preparing`, `Ready for Pickup`) and full order history (`Completed`, `Rejected`, `Cancelled`).
- **FR-ADM-ORD-02**: Admin must be able to accept or reject a `Placed` order.
- **FR-ADM-ORD-03**: Admin must be able to advance order status along valid transitions:
  - `Placed` -> `Accepted`, `Rejected`, or `Cancelled`
  - `Accepted` -> `Preparing` or `Cancelled` *(Admin may cancel an `Accepted` order only before preparation begins, and cannot cancel once it reaches `Preparing`)*
  - `Preparing` -> `Ready for Pickup`
  - `Ready for Pickup` -> `Completed`
- **FR-ADM-ORD-04**: Invalid status transitions (such as moving a `Completed` or `Rejected` order back to `Preparing`, or cancelling an order that has reached `Preparing`) must be rejected by the server.
- **FR-ADM-SALE-01**: Admin must be able to view a simple daily sales summary showing:
  - Total orders placed today
  - Number of completed orders today
  - Total cash revenue from `Completed` orders today
  - Breakdown of today's orders by status

---

## 3. Non-Functional Requirements

### 3.1 Cost & Licensing
- **NFR-COST-01**: Only free and open-source tools and libraries may be used (Python, Flask, SQLite, HTML, CSS, JavaScript, `unittest`).
- **NFR-COST-02**: Zero paid APIs, paid hosting, paid databases, or billing-required external services.
- **NFR-COST-03**: Minimal external dependencies — only Flask (and its built-in dependencies Werkzeug/Jinja2) beyond the Python standard library.

### 3.2 Portability & Environment
- **NFR-ENV-01**: Must run locally on Windows using Python 3.x and `127.0.0.1` / `localhost`.
- **NFR-ENV-02**: Must work offline in a standard local browser (Chrome, Edge, Firefox) without internet access at runtime.

### 3.3 Security & Data Integrity
- **NFR-SEC-01**: All user passwords must be hashed using `werkzeug.security.generate_password_hash` and verified with `check_password_hash`.
- **NFR-SEC-02**: All SQL queries must use parameterized placeholders (`?`) with `sqlite3` to prevent SQL injection.
- **NFR-SEC-03**: Order totals must always be calculated on the server from database prices, never trusted from client-side inputs.
- **NFR-SEC-04**: SQLite foreign keys (`PRAGMA foreign_keys = ON`) must be enabled on database connections.
- **NFR-SEC-05**: The default Admin account must be created securely during database initialization (for example, via an environment variable such as `SMART_CANTEEN_ADMIN_PASSWORD` or an interactive CLI prompt) and stored only as a salted hash. No real Admin password may ever be hardcoded in source code.

### 3.4 Usability & Performance
- **NFR-USE-01**: Clean, responsive, beginner-friendly UI usable on both desktop and mobile viewports.
- **NFR-USE-02**: Clear validation messages and confirmation feedback for user actions (flash messages / inline status updates).
- **NFR-PERF-01**: Local page responses should load within `< 500 ms` under normal single-machine testing loads.

### 3.5 Maintainability & Testability
- **NFR-MAIN-01**: Codebase organized cleanly by responsibility (`config`, `db`, `routes`, `templates`, `static`, `tests`).
- **NFR-TEST-01**: Core workflows must be covered by automated `unittest` tests using an isolated temporary or in-memory SQLite database.

---

## 4. Assumptions and Constraints
- Single-canteen local deployment; concurrent multi-server scaling is out of scope.
- A single default Admin account is created securely during database initialization (in Phase 4) via an environment variable or interactive CLI setup, without hardcoding any real password in source code.
- Monetary values (item prices, subtotals, and order totals) are stored in SQLite as integer paise (`1 INR = 100 paise`, e.g., `2500` = ₹25.00) to avoid floating-point rounding issues, and formatted as Rupees (`₹`) in the UI.
- No real-time WebSockets required; students track order status via page refresh or lightweight JavaScript polling (`fetch`).
