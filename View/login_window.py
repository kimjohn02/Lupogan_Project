import os
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QFrame, QToolButton,
    QGraphicsDropShadowEffect
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont, QPixmap, QColor, QLinearGradient, QPainter, QPainterPath
import qtawesome as qta
from controllers.auth_controller import login

_ASSETS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "icons")

# ── Field styles tuned to TechServe brand palette ──
_FIELD_STYLE = """
    QLineEdit {
        background: transparent;
        border: none;
        font-family: 'Segoe UI', Arial;
        font-size: 12px;
        color: #071428;
    }"""

_FRAME_STYLE = """
    QFrame#inputGroup {
        background: #EEF4FB;
        border: 1.5px solid #BCCFE8;
        border-radius: 10px;
    }
"""

_FRAME_FOCUS_STYLE = """
    QFrame#inputGroup {
        background: #DFF0FB;
        border: 1.5px solid #29ABE2;
        border-radius: 10px;
    }
"""


class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("TechServe — Sign In")
        self.setFixedSize(480, 590)
        self.setObjectName("loginWindow")
        # Deep navy gradient background matching logo
        self.setStyleSheet(
            "QWidget#loginWindow {"
            "background: qlineargradient(x1:0,y1:0,x2:1,y2:1,"
            "stop:0 #EFF6FF, stop:0.5 #F0F4F8, stop:1 #DBEAFE);"
            "}"
        )
        self._show_pass = False
        self._build_ui()

    def _build_ui(self):
        outer = QVBoxLayout(self)
        outer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        outer.setContentsMargins(40, 36, 40, 36)
        outer.setSpacing(0)

        # ── Frosted-glass style white card ──
        card = QFrame()
        card.setObjectName("loginCard")
        card.setStyleSheet("""
            QFrame#loginCard {
                background: rgba(255, 255, 255, 0.97);
                border-radius: 22px;
                border: 1px solid rgba(41, 171, 226, 0.25);
            }
        """)
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(48)
        shadow.setOffset(0, 10)
        shadow.setColor(QColor(21, 101, 192, 40))
        card.setGraphicsEffect(shadow)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(44, 32, 44, 32)
        card_layout.setSpacing(0)
        outer.addWidget(card)

        # ── Logo ──
        logo_lbl = QLabel()
        logo_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_lbl.setStyleSheet("background: transparent;")
        logo_path = os.path.join(_ASSETS, "Logo.png")
        if os.path.exists(logo_path):
            pix = QPixmap(logo_path).scaled(
                118, 118,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            logo_lbl.setPixmap(pix)
        card_layout.addWidget(logo_lbl)
        card_layout.addSpacing(8)

        # ── Brand name ──
        company = QLabel("TechServe")
        company.setAlignment(Qt.AlignmentFlag.AlignCenter)
        company.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        company.setStyleSheet(
            "color: #071428; background: transparent; letter-spacing: 2px;"
        )
        card_layout.addWidget(company)
        card_layout.addSpacing(4)

        # ── Subtitle tag line ──
        tagline = QLabel("Computer Parts & Services")
        tagline.setAlignment(Qt.AlignmentFlag.AlignCenter)
        tagline.setFont(QFont("Segoe UI", 10))
        tagline.setStyleSheet("color: #29ABE2; background: transparent; letter-spacing: 1px;")
        card_layout.addWidget(tagline)
        card_layout.addSpacing(20)

        # ── Thin accent divider ──
        divider = QFrame()
        divider.setFixedHeight(2)
        divider.setStyleSheet(
            "background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            "stop:0 transparent, stop:0.3 #1565C0, stop:0.7 #29ABE2, stop:1 transparent);"
            "border: none; border-radius: 1px;"
        )
        card_layout.addWidget(divider)
        card_layout.addSpacing(20)

        # ── Username ──
        lbl_user = QLabel("Username")
        lbl_user.setFont(QFont("Segoe UI", 11, QFont.Weight.Medium))
        lbl_user.setStyleSheet("color: #1A3056; font-weight: 600; background: transparent;")
        card_layout.addWidget(lbl_user)
        card_layout.addSpacing(6)

        self._user_frame = QFrame()
        self._user_frame.setObjectName("inputGroup")
        self._user_frame.setFixedHeight(44)
        self._user_frame.setStyleSheet(_FRAME_STYLE)
        user_h = QHBoxLayout(self._user_frame)
        user_h.setContentsMargins(12, 0, 12, 0)
        user_h.setSpacing(8)

        user_icon = QLabel()
        user_icon.setPixmap(qta.icon("fa5s.user", color="#1565C0").pixmap(QSize(15, 15)))
        user_icon.setStyleSheet("background: transparent;")
        user_h.addWidget(user_icon)

        self.input_user = QLineEdit()
        self.input_user.setPlaceholderText("Enter username")
        self.input_user.setStyleSheet(_FIELD_STYLE)
        self.input_user.focusInEvent  = lambda e: self._user_frame.setStyleSheet(_FRAME_FOCUS_STYLE)
        self.input_user.focusOutEvent = lambda e: self._user_frame.setStyleSheet(_FRAME_STYLE)
        self.input_user.returnPressed.connect(lambda: self.input_pass.setFocus())
        user_h.addWidget(self.input_user)
        card_layout.addWidget(self._user_frame)
        card_layout.addSpacing(14)

        # ── Password ──
        lbl_pass = QLabel("Password")
        lbl_pass.setFont(QFont("Segoe UI", 11, QFont.Weight.Medium))
        lbl_pass.setStyleSheet("color: #1A3056; font-weight: 600; background: transparent;")
        card_layout.addWidget(lbl_pass)
        card_layout.addSpacing(6)

        self._pass_frame = QFrame()
        self._pass_frame.setObjectName("inputGroup")
        self._pass_frame.setFixedHeight(44)
        self._pass_frame.setStyleSheet(_FRAME_STYLE)
        pass_h = QHBoxLayout(self._pass_frame)
        pass_h.setContentsMargins(12, 0, 12, 0)
        pass_h.setSpacing(8)

        lock_icon = QLabel()
        lock_icon.setPixmap(qta.icon("fa5s.lock", color="#1565C0").pixmap(QSize(15, 15)))
        lock_icon.setStyleSheet("background: transparent;")
        pass_h.addWidget(lock_icon)

        self.input_pass = QLineEdit()
        self.input_pass.setEchoMode(QLineEdit.EchoMode.Password)
        self.input_pass.setPlaceholderText("Enter password")
        self.input_pass.setStyleSheet(_FIELD_STYLE)
        self.input_pass.returnPressed.connect(self._do_login)
        self.input_pass.focusInEvent  = lambda e: self._pass_frame.setStyleSheet(_FRAME_FOCUS_STYLE)
        self.input_pass.focusOutEvent = lambda e: self._pass_frame.setStyleSheet(_FRAME_STYLE)
        pass_h.addWidget(self.input_pass)

        self.btn_eye = QToolButton()
        self.btn_eye.setFixedSize(34, 34)
        self.btn_eye.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_eye.setStyleSheet("""
            QToolButton { background: transparent; border: none; border-radius: 6px; }
            QToolButton:hover { background: rgba(21, 101, 192, 0.08); }
        """)
        self.btn_eye.setIcon(qta.icon("fa5s.eye", color="#1565C0"))
        self.btn_eye.setIconSize(QSize(16, 16))
        self.btn_eye.clicked.connect(self._toggle_password)
        pass_h.addWidget(self.btn_eye)

        card_layout.addWidget(self._pass_frame)
        card_layout.addSpacing(24)

        # ── Sign In button — brand gradient ──
        self.btn_login = QPushButton("  Sign In")
        self.btn_login.setIcon(qta.icon("fa5s.sign-in-alt", color="#FFFFFF"))
        self.btn_login.setIconSize(QSize(16, 16))
        self.btn_login.setFixedHeight(46)
        self.btn_login.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        self.btn_login.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #1565C0, stop:1 #29ABE2);
                color: #FFFFFF;
                border: none;
                border-radius: 12px;
                font-family: 'Segoe UI';
                font-size: 13px;
                font-weight: bold;
                letter-spacing: 1px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #1E79D6, stop:1 #34B8EC);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #0E4F96, stop:1 #1E8FE1);
            }
            QPushButton:disabled { background: #A5C8E8; color: #DDDDDD; }
        """)
        self.btn_login.clicked.connect(self._do_login)
        card_layout.addWidget(self.btn_login)

        # ── Error label ──
        self.lbl_error = QLabel("")
        self.lbl_error.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_error.setStyleSheet(
            "color: #C0392B; font-size: 12px; background: transparent; margin-top: 6px;"
        )
        self.lbl_error.setFixedHeight(20)
        card_layout.addWidget(self.lbl_error)

    def _toggle_password(self):
        self._show_pass = not self._show_pass
        if self._show_pass:
            self.input_pass.setEchoMode(QLineEdit.EchoMode.Normal)
            self.btn_eye.setIcon(qta.icon("fa5s.eye-slash", color="#29ABE2"))
        else:
            self.input_pass.setEchoMode(QLineEdit.EchoMode.Password)
            self.btn_eye.setIcon(qta.icon("fa5s.eye", color="#1565C0"))

    def _do_login(self):
        username = self.input_user.text().strip()
        password = self.input_pass.text()
        if not username or not password:
            self.lbl_error.setText("Please enter username and password.")
            return
        self.lbl_error.setText("")
        self.btn_login.setText("  Signing in...")
        self.btn_login.setEnabled(False)

        user = login(username, password)
        if user:
            from View.main_window import MainWindow
            self.main_window = MainWindow(user)
            self.main_window.show()
            self.close()
        else:
            self.lbl_error.setText("Invalid username or password.")
            self.btn_login.setText("  Sign In")
            self.btn_login.setEnabled(True)
            self.input_pass.clear()
