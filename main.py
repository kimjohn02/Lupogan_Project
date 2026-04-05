import sys
import os

# Ensure project root is in path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt6.QtWidgets import QApplication
from database.db import init_db
from assets.styles.theme import STYLE
from View.login_window import LoginWindow


def main():
    # Initialize the database and seed default admin
    init_db()

    app = QApplication(sys.argv)
    app.setApplicationName("TechServe POS")
    app.setOrganizationName("TechServe")

    # Apply global stylesheet (font-family and font-size handled by STYLE)
    app.setStyleSheet(STYLE)

    # Launch login window
    window = LoginWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
