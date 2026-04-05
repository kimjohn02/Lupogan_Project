import sys
import os
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

errors = []

def test(label, fn):
    try:
        fn()
        print(f"  OK  {label}")
    except Exception as e:
        print(f"  FAIL {label}: {e}")
        errors.append((label, traceback.format_exc()))

print("=== TechServe Diagnostic ===\n")

test("PyQt6 import", lambda: __import__("PyQt6.QtWidgets"))
test("SQLAlchemy import", lambda: __import__("sqlalchemy"))
test("PyMySQL import", lambda: __import__("pymysql"))
test("bcrypt import", lambda: __import__("bcrypt"))

print()
test("database.db import", lambda: __import__("database.db"))
test("MySQL connection", lambda: __import__("database.db").db.engine.connect())
test("init_db", lambda: __import__("database.db").db.init_db())

print()
test("models.user", lambda: __import__("models.user"))
test("models.product", lambda: __import__("models.product"))
test("models.customer", lambda: __import__("models.customer"))
test("models.transaction", lambda: __import__("models.transaction"))
test("models.service", lambda: __import__("models.service"))

print()
test("controllers.auth", lambda: __import__("controllers.auth_controller"))
test("controllers.inventory", lambda: __import__("controllers.inventory_controller"))
test("controllers.pos", lambda: __import__("controllers.pos_controller"))
test("controllers.service", lambda: __import__("controllers.service_controller"))
test("controllers.customer", lambda: __import__("controllers.customer_controller"))

print()
test("assets.styles.theme", lambda: __import__("assets.styles.theme"))
test("View.login_window", lambda: __import__("View.login_window"))
test("View.main_window", lambda: __import__("View.main_window"))
test("View.dashboard_page", lambda: __import__("View.dashboard_page"))
test("View.pos_page", lambda: __import__("View.pos_page"))
test("View.inventory_page", lambda: __import__("View.inventory_page"))
test("View.services_page", lambda: __import__("View.services_page"))
test("View.customers_page", lambda: __import__("View.customers_page"))
test("View.reports_page", lambda: __import__("View.reports_page"))
test("View.settings_page", lambda: __import__("View.settings_page"))
test("View.receipt_dialog", lambda: __import__("View.receipt_dialog"))

print()
if errors:
    print(f"=== {len(errors)} ERROR(S) FOUND ===")
    for label, tb in errors:
        print(f"\n--- {label} ---")
        print(tb)
else:
    print("=== ALL CHECKS PASSED ===")
