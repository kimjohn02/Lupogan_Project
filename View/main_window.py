import os
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QLabel, QStackedWidget, QFrame,
    QStatusBar, QSizePolicy
)
from PyQt6.QtCore import Qt, QTimer, QDateTime, QSize
from PyQt6.QtGui import QFont, QPixmap
import qtawesome as qta

_ASSETS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "icons")
from controllers.auth_controller import logout
from controllers.inventory_controller import get_low_stock_products


NAV_ITEMS = [
    ("fa5s.tachometer-alt", "Dashboard",     "dashboard"),
    ("fa5s.cash-register",  "Point of Sale", "pos"),
    ("fa5s.boxes",          "Inventory",     "inventory"),
    ("fa5s.tools",          "Services",      "services"),
    ("fa5s.users",          "Customers",     "customers"),
    ("fa5s.chart-bar",      "Reports",       "reports"),
    ("fa5s.history",        "Transactions",  "transactions"),
    ("fa5s.cog",            "Settings",      "settings"),
]

# Pages accessible per role
_ROLE_PAGES = {
    "admin":      ["dashboard", "pos", "inventory", "services", "customers", "reports", "transactions", "settings"],
    "cashier":    ["dashboard", "pos", "inventory", "customers", "transactions"],
    "technician": ["dashboard", "services"],
}


class MainWindow(QMainWindow):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.setWindowTitle("TechServe POS — Computer Parts & Services")
        self.setMinimumSize(1200, 720)
        self._pages = {}
        self._nav_buttons = {}
        self._build_ui()
        self._start_clock()
        # Navigate to first allowed page for this role
        first_page = _ROLE_PAGES.get(self.user.role, ["dashboard"])[0]
        self._navigate(first_page)

    # ── Build ──────────────────────────────────────────────────────────────
    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._build_sidebar())

        # Page area
        self.stack = QStackedWidget()
        root.addWidget(self.stack)

        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.lbl_user_status = QLabel()
        self.lbl_clock = QLabel()
        self.status_bar.addWidget(self.lbl_user_status)
        self.status_bar.addPermanentWidget(self.lbl_clock)
        self.lbl_user_status.setText(
            f"   TechServe POS  |  {self.user.full_name}  ({self.user.role.capitalize()})  "
        )
        self.lbl_user_status.setStyleSheet(
            "color: #29ABE2; font-size: 12px; font-weight: 500; background: transparent;"
        )
        self.lbl_clock.setStyleSheet(
            "color: #5C8BB0; font-size: 12px; background: transparent;"
        )
        self.status_bar.setStyleSheet(
            "QStatusBar {"
            "  background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            "    stop:0 #040E20, stop:1 #071428);"
            "  border-top: 1px solid #1A3056;"
            "  padding: 2px;"
            "}"
        )

    def _build_sidebar(self) -> QWidget:
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(224)
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(12, 20, 12, 16)
        layout.setSpacing(3)

        # ── Logo area (no frame/border — just image + text on white bg) ──
        logo_img = QLabel()
        logo_img.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_img.setStyleSheet("background: transparent;")
        _logo_path = os.path.join(_ASSETS, "Logo.png")
        if os.path.exists(_logo_path):
            _pix = QPixmap(_logo_path).scaled(
                80, 80,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            logo_img.setPixmap(_pix)

        shop_label = QLabel("TechServe")
        shop_label.setObjectName("shopLabel")
        shop_label.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        shop_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        shop_label.setStyleSheet(
            "color: #1A2B4A; background: transparent; letter-spacing: 2px;"
        )

        layout.addSpacing(6)
        layout.addWidget(logo_img)
        layout.addSpacing(4)
        layout.addWidget(shop_label)
        layout.addSpacing(14)

        # ── Thin divider under logo ──
        accent_line = QFrame()
        accent_line.setFixedHeight(1)
        accent_line.setStyleSheet(
            "background: #E2E8F0; border: none; margin: 0 4px;"
        )
        layout.addWidget(accent_line)
        layout.addSpacing(8)

        allowed = _ROLE_PAGES.get(self.user.role, ["dashboard"])
        for icon_name, label, key in NAV_ITEMS:
            if key not in allowed:
                continue
            btn = QPushButton(f"   {label}")
            btn.setIcon(qta.icon(icon_name, color='#64748B'))
            btn.setIconSize(QSize(18, 18))
            btn.setObjectName("sidebarBtn")
            btn.setFixedHeight(44)
            btn.clicked.connect(lambda _, k=key: self._navigate(k))
            layout.addWidget(btn)
            self._nav_buttons[key] = btn

        layout.addStretch()

        # ── Separator ──
        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet(
            "background: #E2E8F0; border: none; margin: 0 4px;"
        )
        layout.addWidget(sep)
        layout.addSpacing(6)

        # ── Logout ──
        logout_btn = QPushButton("   Logout")
        logout_btn.setIcon(qta.icon('fa5s.sign-out-alt', color='#DC2626'))
        logout_btn.setIconSize(QSize(16, 16))
        logout_btn.setObjectName("sidebarBtn")
        logout_btn.setFixedHeight(42)
        logout_btn.setStyleSheet(
            "QPushButton { color: #DC2626; text-align: left; border: none; "
            "border-radius: 10px; padding: 10px 18px; background: transparent; font-size: 13px;}"
            "QPushButton:hover { background: #FEF2F2; color: #B91C1C; }"
        )
        logout_btn.clicked.connect(self._logout)
        layout.addWidget(logout_btn)
        return sidebar

    def _get_page(self, key: str) -> QWidget:
        if key not in self._pages:
            page = self._load_page(key)
            self._pages[key] = page
            self.stack.addWidget(page)
        return self._pages[key]

    def _load_page(self, key: str) -> QWidget:
        if key == "dashboard":
            from View.dashboard_page import DashboardPage
            return DashboardPage(self.user)
        elif key == "pos":
            from View.pos_page import POSPage
            return POSPage(self.user)
        elif key == "inventory":
            from View.inventory_page import InventoryPage
            return InventoryPage(self.user)
        elif key == "services":
            from View.services_page import ServicesPage
            return ServicesPage(self.user)
        elif key == "customers":
            from View.customers_page import CustomersPage
            return CustomersPage(self.user)
        elif key == "reports":
            from View.reports_page import ReportsPage
            return ReportsPage()
        elif key == "transactions":
            from View.transaction_history_page import TransactionHistoryPage
            return TransactionHistoryPage()
        elif key == "settings":
            from View.settings_page import SettingsPage
            return SettingsPage(self.user)
        return QWidget()

    # ── Navigation ─────────────────────────────────────────────────────────
    def _navigate(self, key: str):
        page = self._get_page(key)
        self.stack.setCurrentWidget(page)
        # Update active state on buttons
        for k, btn in self._nav_buttons.items():
            btn.setProperty("active", k == key)
            btn.style().unpolish(btn)
            btn.style().polish(btn)
            # Update icon color: white when active, slate when inactive
            icon_name = next((i for i, l, ki in NAV_ITEMS if ki == k), None)
            if icon_name:
                if k == key:
                    btn.setIcon(qta.icon(icon_name, color='#FFFFFF'))
                else:
                    btn.setIcon(qta.icon(icon_name, color='#64748B'))
        # Refresh pages with live data when navigating to them
        if hasattr(page, "refresh"):
            page.refresh()
        # Update low stock badge after any navigation
        self._update_low_stock_badge()

    def _update_low_stock_badge(self):
        if "inventory" not in self._nav_buttons:
            return
        count = len(get_low_stock_products())
        btn = self._nav_buttons["inventory"]
        is_active = btn.property("active")
        if count > 0:
            btn.setText(f" Inventory")
            btn.setIcon(qta.icon('fa5s.boxes', color='#FAB005' if not is_active else '#FFFFFF'))
            btn.setToolTip(f"{count} product(s) at or below reorder level")
        else:
            btn.setText("   Inventory")
            btn.setIcon(qta.icon('fa5s.boxes', color='#FFFFFF' if is_active else '#3A6A8A'))
            btn.setToolTip("")

    # ── Clock ──────────────────────────────────────────────────────────────
    def _start_clock(self):
        self._tick()
        timer = QTimer(self)
        timer.timeout.connect(self._tick)
        timer.start(1000)

    def _tick(self):
        now = QDateTime.currentDateTime().toString("ddd, MMM d yyyy   hh:mm:ss AP")
        self.lbl_clock.setText(f"  {now}  ")

    # ── Logout ─────────────────────────────────────────────────────────────
    def _logout(self):
        logout()
        from View.login_window import LoginWindow
        self.login_window = LoginWindow()
        self.login_window.show()
        self.close()
