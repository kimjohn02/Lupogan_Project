STYLE = """
/* ══════════════════════════════════════════════════════════════
   TechServe POS — Light / White Theme
   Background: #FFFFFF  |  Cards: #F8FAFC  |  Accent: #1565C0
   Inspired by logo: Deep Navy text · Electric Blue accents
═══════════════════════════════════════════════════════════════ */

/* ── Base ── */
QWidget {
    font-family: 'Segoe UI', 'Inter', Arial, sans-serif;
    font-size: 10pt;
    color: #1A2B4A;
    background-color: #F0F4F8;
}
QMainWindow { background-color: #F0F4F8; }
QDialog     { background-color: #FFFFFF; }

/* ── Sidebar ── */
#sidebar {
    background: #FFFFFF;
    border-right: 1.5px solid #E2E8F0;
}
#sidebarBtn {
    background-color: transparent;
    color: #64748B;
    border: none;
    border-radius: 10px;
    padding: 11px 18px;
    text-align: left;
    font-size: 13px;
    font-weight: 500;
}
#sidebarBtn:hover {
    background-color: #F1F5F9;
    color: #1A2B4A;
}
#sidebarBtn[active="true"] {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #1565C0, stop:1 #29ABE2);
    color: #FFFFFF;
    font-weight: bold;
}
#shopLabel {
    font-size: 15px;
    font-weight: bold;
    color: #1A2B4A;
    letter-spacing: 2px;
}

/* ── Cards ── */
#card {
    background-color: #FFFFFF;
    border-radius: 14px;
    border: 1px solid #E2E8F0;
}

/* ── Buttons ── */
QPushButton {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #1E8FE1, stop:1 #1565C0);
    color: white;
    border: none;
    border-radius: 8px;
    padding: 8px 18px;
    font-size: 13px;
    font-weight: 500;
}
QPushButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #29ABE2, stop:1 #1E8FE1);
}
QPushButton:pressed { background: #0E4F96; }
QPushButton:disabled { background: #CBD5E1; color: #94A3B8; }

QPushButton#dangerBtn  { background: #DC2626; }
QPushButton#dangerBtn:hover { background: #EF4444; }

QPushButton#successBtn { background: #16A34A; }
QPushButton#successBtn:hover { background: #22C55E; }

QPushButton#warningBtn { background: #D97706; }
QPushButton#warningBtn:hover { background: #F59E0B; }

QPushButton#outlineBtn {
    background: transparent;
    border: 1.5px solid #1565C0;
    color: #1565C0;
}
QPushButton#outlineBtn:hover { background: #EFF6FF; }

/* ── Inputs ── */
QLineEdit, QTextEdit, QComboBox, QSpinBox, QDoubleSpinBox, QDateEdit, QDateTimeEdit {
    background-color: #FFFFFF;
    border: 1.5px solid #CBD5E1;
    border-radius: 8px;
    padding: 7px 12px;
    color: #1A2B4A;
    selection-background-color: #1565C0;
    selection-color: #FFFFFF;
}
QLineEdit:focus, QTextEdit:focus, QComboBox:focus,
QSpinBox:focus, QDoubleSpinBox:focus, QDateEdit:focus, QDateTimeEdit:focus {
    border: 1.5px solid #1565C0;
    background-color: #EFF6FF;
}
QLineEdit::placeholder { color: #94A3B8; }

QComboBox::drop-down { border: none; width: 24px; }
QComboBox::down-arrow { width: 10px; height: 10px; }
QComboBox QAbstractItemView {
    background-color: #FFFFFF;
    border: 1.5px solid #CBD5E1;
    border-radius: 6px;
    selection-background-color: #1565C0;
    selection-color: #FFFFFF;
    padding: 4px;
    color: #1A2B4A;
}

QSpinBox::up-button, QSpinBox::down-button,
QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {
    background: #E2E8F0;
    border-radius: 3px;
    width: 18px;
}

/* ── Tables ── */
QTableWidget {
    background-color: #FFFFFF;
    gridline-color: #E2E8F0;
    border: 1px solid #CBD5E1;
    border-radius: 10px;
    selection-background-color: #1565C0;
    alternate-background-color: #F8FAFC;
    color: #1A2B4A;
}
QTableWidget::item {
    padding: 7px 10px;
    border-bottom: 1px solid #F1F5F9;
    color: #1A2B4A;
}
QTableWidget::item:selected {
    background-color: #1565C0;
    color: #FFFFFF;
}
QTableWidget::item:hover { background-color: #EFF6FF; }
QHeaderView::section {
    background-color: #F1F5F9;
    color: #1565C0;
    padding: 9px 10px;
    border: none;
    border-bottom: 2px solid #1565C0;
    font-weight: bold;
    font-size: 12px;
    letter-spacing: 0.5px;
}
QHeaderView { background-color: #F1F5F9; }

/* ── Scrollbar ── */
QScrollBar:vertical {
    background: #F1F5F9;
    width: 7px;
    border-radius: 4px;
    margin: 2px;
}
QScrollBar::handle:vertical {
    background: #CBD5E1;
    border-radius: 4px;
    min-height: 30px;
}
QScrollBar::handle:vertical:hover { background: #1565C0; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar:horizontal { height: 7px; }
QScrollBar::handle:horizontal { background: #CBD5E1; border-radius: 4px; }

/* ── Labels ── */
QLabel#sectionTitle {
    font-size: 20px;
    font-weight: bold;
    color: #1A2B4A;
    background: transparent;
}

/* ── Form Labels ── */
QFormLayout QLabel { color: #64748B; font-size: 12px; }

/* ── Status bar ── */
QStatusBar {
    background: #071428;
    border-top: 2px solid #1565C0;
    color: #7EC8E3;
}
QStatusBar::item { border: none; }

/* ── Tab widget ── */
QTabBar::tab {
    background: #F1F5F9;
    color: #64748B;
    padding: 9px 20px;
    border: 1px solid #CBD5E1;
    border-bottom: none;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    margin-right: 2px;
    font-size: 13px;
    color: #1A2B4A;
}
QTabBar::tab:selected {
    background: #FFFFFF;
    color: #1565C0;
    font-weight: bold;
    border-bottom: 2px solid #1565C0;
}
QTabBar::tab:hover:!selected { background: #EFF6FF; color: #1565C0; }
QTabWidget::pane {
    border: 1px solid #CBD5E1;
    border-radius: 0 8px 8px 8px;
    background: #FFFFFF;
}

/* ── GroupBox ── */
QGroupBox {
    border: 1.5px solid #CBD5E1;
    border-radius: 10px;
    margin-top: 14px;
    padding-top: 10px;
    color: #64748B;
    font-weight: bold;
    background: #FFFFFF;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    top: -7px;
    padding: 0 6px;
    color: #1565C0;
    background: #FFFFFF;
}

/* ── Tooltips ── */
QToolTip {
    background: #1A2B4A;
    color: #FFFFFF;
    border: 1px solid #1565C0;
    border-radius: 6px;
    padding: 5px 8px;
    font-size: 12px;
}

/* ── Message box ── */
QMessageBox { background: #FFFFFF; }
QMessageBox QLabel { color: #1A2B4A; }

/* ── Scroll Area ── */
QScrollArea { background: transparent; border: none; }
"""
