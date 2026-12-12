# Testing Strategy and Test Plan
## Smart Canteen – Canteen Management and Online Food Ordering System

---

## 1. Testing Objectives
- Verify that every Student and Admin requirement in `REQUIREMENTS.md` works accurately.
- Ensure authentication, role-based access control, price integrity, and order status transition rules cannot be bypassed.
- Use **Python's built-in `unittest` framework** with Flask's `test_client()` and temporary isolated SQLite databases so tests never alter development data.

---

## 2. Testing Levels

### 2.1 Unit & Integration Tests (`unittest` — Phase 7)
Automated test files planned under `tests/`:
- `tests/test_auth.py` — Registration validation, duplicate checks, password hashing, login/logout, role protection.
- `tests/test_menu.py` — Menu browsing, keyword search, category filter, admin category/item CRUD, availability toggles.
- `tests/test_cart_orders.py` — Cart add/increment/decrement/remove, server-side total calculation, unavailable item rejection, order creation, Order ID format, student order cancellation.
- `tests/test_admin_orders.py` — Order acceptance/rejection, valid & invalid status transitions, daily sales summary totals.

### 2.2 Manual Functional & UI Testing (Phases 2–7)
- Verify layouts, forms, flash messages, responsive CSS, and end-to-end browser workflows on Windows (Chrome/Edge).

---

## 3. Planned Automated Test Cases (`unittest`)

| Test ID | Module | Test Scenario | Expected Result |
| :--- | :--- | :--- | :--- |
| **TC-AUTH-01** | `test_auth` | Register valid new student | Redirects to login; user saved with `role='student'` and hashed password (not plain text). |
| **TC-AUTH-02** | `test_auth` | Register with duplicate email or roll number | Registration rejected with validation message; no duplicate row created. |
| **TC-AUTH-03** | `test_auth` | Login with valid student credentials | Session established; redirected to `/menu`. |
| **TC-AUTH-04** | `test_auth` | Login with wrong password | Rejected; session remains unauthenticated. |
| **TC-AUTH-05** | `test_auth` | Student tries to access `GET /admin/dashboard` | Access denied (`403 Forbidden`). |
| **TC-AUTH-06** | `test_auth` | Unauthenticated user tries `POST /orders/place` | Redirected to `/login` (or `401`). |
| **TC-AUTH-07** | `test_auth` | Initialize DB with `SMART_CANTEEN_ADMIN_PASSWORD` env var | Admin account created with hashed password; no plain-text password stored or hardcoded. |
| **TC-MENU-01** | `test_menu` | Admin creates a category and food item | Item appears on `GET /menu` with correct price (stored in integer paise, formatted in Rupees) and availability. |
| **TC-MENU-02** | `test_menu` | Search `/menu?q=dosa` and filter `?category_id=` | Only matching items are returned/rendered. |
| **TC-MENU-03** | `test_menu` | Admin toggles item availability to `0` (`Unavailable`) | Item shows as unavailable and cannot be added to cart. |
| **TC-MENU-04** | `test_menu` | Admin deletes a menu item referenced in a past order | Item removed from `menu_items`; historical `order_items` snapshot remains intact. |
| **TC-CART-01** | `test_cart_orders` | Add item, increase quantity, decrease quantity to `0` | Quantity updates properly; quantity `0` removes item from cart. |
| **TC-CART-02** | `test_cart_orders` | Place order with empty cart | Rejected with error; no order created in DB. |
| **TC-CART-03** | `test_cart_orders` | Place valid order with multiple items | Order created with status `Placed`, `payment_method='Cash at Counter'`, valid `SC-YYYYMMDD-XXXX` Order ID, exact integer paise `total_amount`/`subtotal`, and cart cleared. |
| **TC-CART-04** | `test_cart_orders` | Item becomes unavailable before checkout | `POST /orders/place` blocks order and keeps student on cart with warning. |
| **TC-CART-05** | `test_cart_orders` | Student cancels own `Placed` order | Status updates to `Cancelled`. |
| **TC-CART-06** | `test_cart_orders` | Student tries to cancel an `Accepted` or `Preparing` order | Rejected; status remains unchanged. |
| **TC-CART-07** | `test_cart_orders` | Student A tries to view Student B's order `/orders/<order_code>` | Access denied (`403 Forbidden`). |
| **TC-ADM-01** | `test_admin_orders` | Admin advances order `Placed -> Accepted -> Preparing -> Ready for Pickup -> Completed` | Each transition succeeds and updates `updated_at`. |
| **TC-ADM-02** | `test_admin_orders` | Admin rejects a `Placed` order | Status becomes `Rejected`. |
| **TC-ADM-03** | `test_admin_orders` | Admin cancels an `Accepted` order before preparation begins | Status updates to `Cancelled`. |
| **TC-ADM-04** | `test_admin_orders` | Admin attempts invalid transitions (`Preparing -> Cancelled`, `Rejected -> Completed`, `Completed -> Preparing`) | Rejected with error; status remains unchanged. |
| **TC-ADM-05** | `test_admin_orders` | Daily sales summary with `Completed`, `Placed`, and `Rejected` orders | Only `Completed` orders from today are counted in cash revenue (integer paise sum); status counts match DB. |

---

## 4. Test Execution Plan (Phase 7)
1. Each `unittest.TestCase` will create a temporary SQLite file (using Python `tempfile`) in `setUp()`, initialize schema via `init_db()`, and delete it in `tearDown()`.
2. Run all tests from the project root on Windows using:
   ```powershell
   python -m unittest discover -s tests -v
   ```
3. All tests must pass with zero skipped assertions before moving to Phase 8.

---

## 5. Phase 0 Verification Checklist
Before completing Phase 0, the following documentation checks are performed:
- [x] `docs/` folder created with all 7 required Markdown files.
- [x] Functional and non-functional requirements cover all Student, Admin, Status, Payment, and Cost requirements.
- [x] All 6 required diagram types are planned and included in `ARCHITECTURE.md`.
- [x] Database table plans are documented without creating any actual `.db` file or tables.
- [x] Routes, status names, table names, and phases agree across all 7 files.
- [x] Zero application code created during Phase 0.
