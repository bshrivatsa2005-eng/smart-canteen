"""Automated unittest suite for Phase 4 SQLite schema & authentication."""

import os
import sqlite3
import tempfile
import unittest

from app import create_app
from app.db import create_connection, init_db


class DatabaseAndAuthTestCase(unittest.TestCase):
    """Test SQLite schema initialization, seeding, and authentication workflows."""

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.temp_dir.name, "test_smart_canteen.db")
        self.prev_admin_pw = os.environ.pop("SMART_CANTEEN_ADMIN_PASSWORD", None)
        self.prev_admin_email = os.environ.pop("SMART_CANTEEN_ADMIN_EMAIL", None)

        self.app = create_app(
            {
                "TESTING": True,
                "DATABASE_PATH": self.db_path,
                "SECRET_KEY": "unit-test-secret",
            }
        )
        self.client = self.app.test_client()

    def tearDown(self):
        if self.prev_admin_pw is not None:
            os.environ["SMART_CANTEEN_ADMIN_PASSWORD"] = self.prev_admin_pw
        else:
            os.environ.pop("SMART_CANTEEN_ADMIN_PASSWORD", None)

        if self.prev_admin_email is not None:
            os.environ["SMART_CANTEEN_ADMIN_EMAIL"] = self.prev_admin_email
        else:
            os.environ.pop("SMART_CANTEEN_ADMIN_EMAIL", None)

        self.temp_dir.cleanup()

    def test_database_tables_foreign_keys_and_idempotent_seeding(self):
        """All 5 tables, foreign keys, integer paise, and non-duplicate seeds work."""
        conn = create_connection(self.db_path)
        try:
            tables = {
                row["name"]
                for row in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type = 'table'"
                ).fetchall()
            }
            self.assertTrue(
                {"users", "categories", "menu_items", "orders", "order_items"}.issubset(
                    tables
                )
            )

            fk_enabled = conn.execute("PRAGMA foreign_keys;").fetchone()[0]
            self.assertEqual(fk_enabled, 1)

            with self.assertRaises(sqlite3.IntegrityError):
                conn.execute(
                    """
                    INSERT INTO menu_items (category_id, name, description, price, is_available)
                    VALUES (9999, 'Invalid Item', 'Bad FK', 1000, 1)
                    """
                )
            conn.rollback()
        finally:
            conn.close()

        # Re-run init_db and verify seed counts do not duplicate.
        init_db(db_path=self.db_path)
        conn = create_connection(self.db_path)
        try:
            cat_count = conn.execute("SELECT COUNT(*) FROM categories").fetchone()[0]
            item_count = conn.execute("SELECT COUNT(*) FROM menu_items").fetchone()[0]
            self.assertEqual(cat_count, 4)
            self.assertEqual(item_count, 12)

            puff_price = conn.execute(
                "SELECT price FROM menu_items WHERE name = ?", ("Veg Masala Puff",)
            ).fetchone()["price"]
            self.assertIsInstance(puff_price, int)
            self.assertEqual(puff_price, 2250)
        finally:
            conn.close()

    def test_secure_admin_initialization_via_env_var(self):
        """Admin account is created hashed from env var and skipped when unset."""
        conn = create_connection(self.db_path)
        try:
            admins_before = conn.execute(
                "SELECT COUNT(*) FROM users WHERE role = 'admin'"
            ).fetchone()[0]
            self.assertEqual(admins_before, 0)
        finally:
            conn.close()

        os.environ["SMART_CANTEEN_ADMIN_EMAIL"] = "staff@canteen.local"
        os.environ["SMART_CANTEEN_ADMIN_PASSWORD"] = "StaffTest#99"
        created = init_db(db_path=self.db_path)
        self.assertTrue(created)

        conn = create_connection(self.db_path)
        try:
            admin = conn.execute(
                "SELECT email, password_hash, role FROM users WHERE role = 'admin'"
            ).fetchone()
            self.assertIsNotNone(admin)
            self.assertEqual(admin["email"], "staff@canteen.local")
            self.assertNotEqual(admin["password_hash"], "StaffTest#99")
            self.assertEqual(admin["role"], "admin")
        finally:
            conn.close()

        # Calling init_db again must not create a second admin.
        self.assertFalse(init_db(db_path=self.db_path))

    def test_student_registration_and_duplicate_rejection(self):
        """Valid student registers with hashed password; duplicates are rejected."""
        resp = self.client.post(
            "/register",
            data={
                "full_name": "Aarav Sharma",
                "email": "aarav@college.edu",
                "roll_number": "cs2026001",
                "password": "StudentPass#1",
                "confirm_password": "StudentPass#1",
            },
            follow_redirects=False,
        )
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(resp.location.endswith("/login"))

        conn = create_connection(self.db_path)
        try:
            user = conn.execute(
                "SELECT full_name, email, roll_number, password_hash, role FROM users WHERE email = ?",
                ("aarav@college.edu",),
            ).fetchone()
            self.assertIsNotNone(user)
            self.assertEqual(user["roll_number"], "CS2026001")
            self.assertEqual(user["role"], "student")
            self.assertNotEqual(user["password_hash"], "StudentPass#1")
        finally:
            conn.close()

        # Duplicate email
        dup_email = self.client.post(
            "/register",
            data={
                "full_name": "Another Student",
                "email": "AARAV@college.edu",
                "roll_number": "CS2026002",
                "password": "StudentPass#1",
                "confirm_password": "StudentPass#1",
            },
        )
        self.assertEqual(dup_email.status_code, 400)
        self.assertIn("email address already exists", dup_email.get_data(as_text=True))

        # Duplicate roll number
        dup_roll = self.client.post(
            "/register",
            data={
                "full_name": "Third Student",
                "email": "third@college.edu",
                "roll_number": "CS2026001",
                "password": "StudentPass#1",
                "confirm_password": "StudentPass#1",
            },
        )
        self.assertEqual(dup_roll.status_code, 400)
        self.assertIn("roll number is already registered", dup_roll.get_data(as_text=True))

    def test_login_logout_and_role_protection(self):
        """Login, logout, protected account page, and admin role checks work."""
        # Unauthenticated users are redirected to login.
        unauth_account = self.client.get("/account", follow_redirects=False)
        self.assertEqual(unauth_account.status_code, 302)
        self.assertIn("/login", unauth_account.location)

        unauth_admin = self.client.get("/admin/dashboard", follow_redirects=False)
        self.assertEqual(unauth_admin.status_code, 302)
        self.assertIn("/admin/login", unauth_admin.location)

        # Register and test wrong password first.
        self.client.post(
            "/register",
            data={
                "full_name": "Priya Verma",
                "email": "priya@college.edu",
                "roll_number": "EC2026010",
                "password": "ValidPassword#1",
                "confirm_password": "ValidPassword#1",
            },
        )
        bad_login = self.client.post(
            "/login",
            data={"email": "priya@college.edu", "password": "WrongPassword"},
        )
        self.assertEqual(bad_login.status_code, 401)
        self.assertIn("Invalid email or password", bad_login.get_data(as_text=True))

        # Student cannot log into dedicated /admin/login portal.
        student_on_admin_login = self.client.post(
            "/admin/login",
            data={"email": "priya@college.edu", "password": "ValidPassword#1"},
        )
        self.assertEqual(student_on_admin_login.status_code, 403)

        # Valid student login -> redirects to /menu, can access /account, blocked from /admin/dashboard.
        good_login = self.client.post(
            "/login",
            data={"email": "priya@college.edu", "password": "ValidPassword#1"},
            follow_redirects=False,
        )
        self.assertEqual(good_login.status_code, 302)
        self.assertTrue(good_login.location.endswith("/menu"))

        account_page = self.client.get("/account")
        self.assertEqual(account_page.status_code, 200)
        self.assertIn("Priya Verma", account_page.get_data(as_text=True))

        forbidden_admin = self.client.get("/admin/dashboard")
        self.assertEqual(forbidden_admin.status_code, 403)

        # Logout clears session.
        logout_resp = self.client.post("/logout", follow_redirects=False)
        self.assertEqual(logout_resp.status_code, 302)
        after_logout = self.client.get("/account", follow_redirects=False)
        self.assertEqual(after_logout.status_code, 302)

        # Create admin and verify admin login & portal access.
        init_db(
            db_path=self.db_path,
            admin_email="admin@canteen.local",
            admin_password="AdminTestPassword#1",
        )
        admin_login = self.client.post(
            "/admin/login",
            data={"email": "admin@canteen.local", "password": "AdminTestPassword#1"},
            follow_redirects=False,
        )
        self.assertEqual(admin_login.status_code, 302)
        self.assertTrue(admin_login.location.endswith("/admin/dashboard"))

        admin_portal = self.client.get("/admin/dashboard")
        self.assertEqual(admin_portal.status_code, 200)
        self.assertIn("Smart Canteen Admin Portal", admin_portal.get_data(as_text=True))

    def test_existing_pages_preserved_with_sqlite(self):
        """Homepage, menu search/filter, and health check still work via SQLite."""
        self.assertEqual(self.client.get("/").status_code, 200)
        menu_resp = self.client.get("/menu?q=dosa")
        self.assertEqual(menu_resp.status_code, 200)
        self.assertIn("Masala Dosa", menu_resp.get_data(as_text=True))

        cat_resp = self.client.get("/menu?category_id=1")
        self.assertEqual(cat_resp.status_code, 200)
        self.assertIn("Crispy Samosa", cat_resp.get_data(as_text=True))

        health_resp = self.client.get("/health")
        self.assertEqual(health_resp.status_code, 200)
        self.assertEqual(health_resp.get_json()["status"], "ok")


if __name__ == "__main__":
    unittest.main()
