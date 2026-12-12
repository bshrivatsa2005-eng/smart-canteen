# Routes and API Documentation
## Smart Canteen – Canteen Management and Online Food Ordering System

This document defines the planned HTTP routes, request parameters, authorization rules, and responses for Smart Canteen. Standard browser pages return rendered HTML templates (with flash messages and redirects on form submissions), while optional AJAX helpers return JSON where noted.

---

## 1. Access Roles & Conventions

- **Public**: Accessible without logging in.
- **Student (`student`)**: Requires an active authenticated Flask session (`session['user_id']`).
- **Admin (`admin`)**: Requires an active authenticated session with `session['role'] == 'admin'`.
- **Unauthenticated access** to protected routes redirects to `GET /login` (or returns HTTP `401` for JSON requests).
- **Unauthorized role access** (e.g., Student accessing `/admin/*`) returns HTTP `403 Forbidden`.

---

## 2. Public & Menu Routes (`main_routes.py`)

### `GET /`
- **Access**: Public
- **Description**: Renders the Smart Canteen homepage (`index.html`) with featured available items and navigation links.
- **Response**: `200 OK` (HTML)

### `GET /menu`
- **Access**: Public (ordering controls enabled when logged in as Student)
- **Query Parameters**:
  - `q` *(optional string)*: Keyword search matched against `menu_items.name` and `menu_items.description`.
  - `category_id` *(optional int)*: Filter items by active category ID.
- **Response**: `200 OK` (HTML rendering `menu.html` with categories and matching items).

---

## 3. Authentication Routes (`auth_routes.py`)

### `GET /register` & `POST /register`
- **Access**: Public (redirects away if already logged in)
- **Form Fields (`POST`)**:
  - `full_name` *(required string)*
  - `email` *(required unique email)*
  - `roll_number` *(required unique string for students)*
  - `password` *(required string, min length 6)*
  - `confirm_password` *(must match `password`)*
- **Behavior**:
  - Validates fields and checks uniqueness of `email` and `roll_number` in `users`.
  - Hashes password with `generate_password_hash` and inserts user with `role = 'student'`.
  - On success: flashes confirmation and redirects to `GET /login`.
  - On validation error: re-renders `register.html` with error message (`400 Bad Request` or flash).

### `GET /login` & `POST /login`
- **Access**: Public (also reachable via `/admin/login` alias if desired)
- **Form Fields (`POST`)**:
  - `email` *(required string)*
  - `password` *(required string)*
- **Behavior**:
  - Queries `users` by `email` and checks `check_password_hash`.
  - On success: sets `session['user_id']`, `session['user_name']`, `session['role']`.
    - Redirects `admin` -> `/admin/dashboard`
    - Redirects `student` -> `/menu`
  - On failure: displays invalid credentials message without revealing whether email or password failed.

### `POST /logout`
- **Access**: Authenticated (`student` or `admin`)
- **Behavior**: Clears Flask `session` (including any active cart) and redirects to `GET /`.

---

## 4. Student Cart & Order Routes (`cart_routes.py`)

### `GET /cart`
- **Access**: Student
- **Description**: Reads `session['cart']`, queries current prices and availability from `menu_items`, computes line subtotals and total bill, and renders `cart.html`.
- **Response**: `200 OK` (HTML)

### `POST /cart/add`
- **Access**: Student
- **Form / JSON Fields**:
  - `menu_item_id` *(required int)*
  - `quantity` *(optional int, default `1`, must be `>= 1`)*
- **Behavior**:
  - Verifies item exists in `menu_items` and `is_available == 1`.
  - Increments quantity in `session['cart']`.
- **Response**: Redirects back to `/menu` or `/cart` with flash message (or JSON `{ "ok": true, "cart_count": N }` if `Accept: application/json`).

### `POST /cart/update`
- **Access**: Student
- **Form / JSON Fields**:
  - `menu_item_id` *(required int)*
  - `action` *(optional: `increase`, `decrease`)* OR `quantity` *(int)*
- **Behavior**:
  - Updates quantity in `session['cart']`.
  - If resulting quantity `<= 0`, removes the item from `session['cart']`.
- **Response**: Redirects to `/cart` (or JSON updated subtotal & total bill).

### `POST /cart/remove`
- **Access**: Student
- **Form Fields**: `menu_item_id` *(required int)*
- **Behavior**: Removes item from `session['cart']` and redirects to `/cart`.

### `POST /orders/place`
- **Access**: Student
- **Form Fields**:
  - `notes` *(optional string, e.g., "Less spicy")*
- **Behavior**:
  1. Verifies `session['cart']` is not empty.
  2. Queries `menu_items` in SQLite for every cart item; aborts if any item was deleted or has `is_available == 0`.
  3. Computes `unit_price`, `subtotal`, and `total_amount` strictly on the server in integer paise.
  4. Generates unique `order_code` (`SC-YYYYMMDD-XXXX`).
  5. Inserts row into `orders` (`status = 'Placed'`, `payment_method = 'Cash at Counter'`) and rows into `order_items` inside a single SQLite transaction.
  6. Clears `session['cart']`.
- **Response**: Redirects to `GET /orders/<order_code>` showing the generated Order ID.

### `GET /orders`
- **Access**: Student
- **Description**: Lists all orders belonging to `session['user_id']`, ordered newest first, showing Order ID, date/time, total bill, and current status.

### `GET /orders/<order_code>`
- **Access**: Student (must own the order)
- **Description**: Displays full details for a single order: Order ID, status tracker (`Placed` -> `Accepted` -> `Preparing` -> `Ready for Pickup` -> `Completed`), item breakdown, total bill, and payment note (`Cash at Counter`).
- **Error Cases**: `404` if order does not exist; `403` if order belongs to another student.

### `POST /orders/<order_code>/cancel`
- **Access**: Student (must own the order)
- **Behavior**:
  - Checks `orders.status == 'Placed'`.
  - If `Placed`, updates status to `'Cancelled'` and `updated_at`.
  - Otherwise flashes error (`400` / redirect) explaining the order can no longer be cancelled.

---

## 5. Admin Routes (`admin_routes.py`)

All routes below require `session['role'] == 'admin'`.

### `GET /admin/dashboard`
- **Description**: Displays summary metrics for today:
  - Incoming active orders count (`Placed`, `Accepted`, `Preparing`, `Ready for Pickup`)
  - Today's total orders, completed orders count, and total cash sales (`SUM(total_amount)` in paise, formatted as Rupees, where `status = 'Completed'` and `DATE(created_at) == current_local_date`)
  - Status breakdown table

### `GET /admin/categories` & `POST /admin/categories`
- **Description**: Lists all categories (`GET`) and creates a new category (`POST` with `name`, optional `description`).

### `POST /admin/categories/<int:category_id>/edit`
- **Form Fields**: `name`, `description`
- **Description**: Updates category details.

### `POST /admin/categories/<int:category_id>/toggle`
- **Description**: Flips `categories.is_active` (`1` <-> `0`).

### `GET /admin/menu`
- **Description**: Lists all menu items (both available and unavailable) with category name, price (formatted from paise), and action controls.

### `POST /admin/menu/add`
- **Form Fields**: `name`, `category_id`, `price` (`>= 0`, entered in Rupees and converted to integer paise on the server), `description`, `is_available` (checkbox/flag)
- **Description**: Validates inputs and inserts a new row into `menu_items`.

### `POST /admin/menu/<int:item_id>/edit`
- **Form Fields**: `name`, `category_id`, `price` (converted to integer paise on the server), `description`
- **Description**: Updates an existing menu item and sets `updated_at`.

### `POST /admin/menu/<int:item_id>/availability`
- **Description**: Toggles `menu_items.is_available` between `1` and `0`.

### `POST /admin/menu/<int:item_id>/delete`
- **Description**: Deletes the menu item from `menu_items`. Past `order_items` keep their `item_name` and `unit_price` snapshots (`menu_item_id` becomes `NULL`).

### `GET /admin/orders`
- **Query Parameters**:
  - `status` *(optional string)*: Filter by specific status or view group (`active` vs `history`).
- **Description**: Displays incoming orders (`Placed` first) and full order history with customer name/roll number, items ordered, total bill, and status action buttons.

### `POST /admin/orders/<order_code>/status`
- **Form / JSON Fields**:
  - `status` *(required string)*: Target status (`Accepted`, `Rejected`, `Preparing`, `Ready for Pickup`, `Completed`, `Cancelled`)
  - `notes` *(optional string, e.g., reason if Rejected)*
- **Behavior**:
  - Validates transition against the allowed transition table in `ARCHITECTURE.md` (Admin may cancel `Placed` or `Accepted` orders before preparation begins, and cannot cancel once an order reaches `Preparing`).
  - Updates `orders.status`, `orders.notes` (if provided), and `orders.updated_at`.
  - Rejects invalid transitions with an error message (`400 Bad Request` / flash error).

### `GET /api/orders/<order_code>/status` *(Optional Lightweight Polling Endpoint)*
- **Access**: Student (owner) or Admin
- **Response (`200 OK` JSON)**:
```json
{
  "order_code": "SC-20261209-0001",
  "status": "Preparing",
  "updated_at": "2026-12-09 12:15:30"
}
```
