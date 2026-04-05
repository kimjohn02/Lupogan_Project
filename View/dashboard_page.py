import os
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QGridLayout, QScrollArea, QTableWidget,
    QTableWidgetItem, QHeaderView, QPushButton, QSizePolicy,
    QDialog, QDialogButtonBox
)
from PyQt6.QtCore import Qt, QSize, pyqtSignal
from PyQt6.QtGui import QFont, QColor, QCursor
from datetime import datetime
import matplotlib
import matplotlib.patches as mpatches
import qtawesome as qta

_ASSETS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "icons")
matplotlib.use('QtAgg')
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from controllers.pos_controller import get_dashboard_stats
from controllers.inventory_controller import get_low_stock_products
from controllers.service_controller import get_active_service_jobs, get_service_job_status_counts

_BG     = "#FFFFFF"
_TEXT   = "#64748B"
_GRID   = "#E2E8F0"
_ACCENT = "#1565C0"
_STATUS_COLORS = {
    "Pending": "#D97706", "In Progress": "#1565C0",
    "Completed": "#16A34A", "Released": "#0891B2", "Cancelled": "#DC2626",
}


# ─────────────────────────────────────────────────────────────────────────────
# Detail popup dialogs
# ─────────────────────────────────────────────────────────────────────────────

# ─────────────────────────────────────────────────────────────────────────────
# Stat card detail popups
# ─────────────────────────────────────────────────────────────────────────────

def _show_today_sales_detail(parent, transactions):
    """Popup listing today's transactions."""
    dlg = QDialog(parent)
    dlg.setWindowTitle("Today's Sales — ")
    dlg.setMinimumSize(560, 360)
    dlg.setStyleSheet("QDialog { background: #F0F4F8; }")
    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(20, 20, 20, 16)
    lay.setSpacing(12)

    # Header banner
    total = sum(t.total_amount for t in transactions)
    banner = QFrame()
    banner.setStyleSheet("""
        QFrame {
            background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 #16A34A, stop:1 #22C55E);
            border-radius: 12px;
        }
    """)
    b_lay = QHBoxLayout(banner)
    b_lay.setContentsMargins(18, 14, 18, 14)
    ico = QLabel()
    ico.setPixmap(qta.icon("fa5s.money-bill-wave", color="white").pixmap(QSize(28, 28)))
    ico.setStyleSheet("background: transparent;")
    b_lay.addWidget(ico)
    b_lay.addSpacing(10)
    title_col = QVBoxLayout()
    title_col.setSpacing(2)
    t1 = QLabel("Today's Sales")
    t1.setStyleSheet("color: #BBF7D0; font-size: 11px; font-weight: bold; background: transparent;")
    t2 = QLabel(f"₱{total:,.2f}")
    t2.setStyleSheet("color: #FFFFFF; font-size: 22px; font-weight: bold; background: transparent;")
    t3 = QLabel(f"{len(transactions)} transaction{'s' if len(transactions)!=1 else ''} today")
    t3.setStyleSheet("color: #86EFAC; font-size: 10px; background: transparent;")
    title_col.addWidget(t1)
    title_col.addWidget(t2)
    title_col.addWidget(t3)
    b_lay.addLayout(title_col)
    b_lay.addStretch()
    lay.addWidget(banner)

    # Table
    tbl = QTableWidget()
    tbl.setColumnCount(5)
    tbl.setHorizontalHeaderLabels(["Txn #", "Time", "Payment", "Discount", "Total"])
    tbl.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    tbl.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
    tbl.verticalHeader().setVisible(False)
    tbl.setAlternatingRowColors(True)
    tbl.setStyleSheet("""
        QTableWidget { background:#FFFFFF; alternate-background-color:#F8FAFC;
            gridline-color:#E2E8F0; border:1px solid #E2E8F0;
            border-radius:8px; color:#1A2B4A; }
        QTableWidget::item { padding:6px 10px; border:none; }
        QHeaderView::section { background:#F1F5F9; color:#16A34A;
            font-weight:bold; font-size:11px; border:none;
            border-bottom:2px solid #16A34A; padding:6px 10px; }
    """)
    tbl.setRowCount(len(transactions))
    for row, t in enumerate(transactions):
        tbl.setItem(row, 0, QTableWidgetItem(f"#{t.id:06d}"))
        time_str = t.date.strftime("%I:%M %p") if t.date else "—"
        tbl.setItem(row, 1, QTableWidgetItem(time_str))
        tbl.setItem(row, 2, QTableWidgetItem(t.payment_method or "—"))
        disc = QTableWidgetItem(f"₱{t.discount:,.2f}")
        disc.setForeground(QColor("#D97706"))
        tbl.setItem(row, 3, disc)
        tot = QTableWidgetItem(f"₱{t.total_amount:,.2f}")
        tot.setForeground(QColor("#16A34A"))
        tot.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        tbl.setItem(row, 4, tot)
    lay.addWidget(tbl)

    btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
    btns.setStyleSheet("""
        QPushButton { background:#16A34A; color:white; border:none;
            border-radius:8px; padding:6px 20px; font-weight:bold; }
        QPushButton:hover { background:#22C55E; }
    """)
    btns.rejected.connect(dlg.accept)
    lay.addWidget(btns)
    dlg.exec()


def _show_low_stock_detail(parent, low_stock):
    """Popup listing all low-stock products."""
    dlg = QDialog(parent)
    dlg.setWindowTitle("Low Stock Items ")
    dlg.setMinimumSize(520, 340)
    dlg.setStyleSheet("QDialog { background: #F0F4F8; }")
    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(20, 20, 20, 16)
    lay.setSpacing(12)

    # Header
    banner = QFrame()
    banner.setStyleSheet("""
        QFrame {
            background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 #D97706, stop:1 #F59E0B);
            border-radius: 12px;
        }
    """)
    b_lay = QHBoxLayout(banner)
    b_lay.setContentsMargins(18, 14, 18, 14)
    ico = QLabel()
    ico.setPixmap(qta.icon("fa5s.exclamation-triangle", color="white").pixmap(QSize(28, 28)))
    ico.setStyleSheet("background: transparent;")
    b_lay.addWidget(ico)
    b_lay.addSpacing(10)
    title_col = QVBoxLayout()
    title_col.setSpacing(2)
    t1 = QLabel("Low Stock Alerts")
    t1.setStyleSheet("color: #FEF3C7; font-size: 11px; font-weight: bold; background: transparent;")
    t2 = QLabel(f"{len(low_stock)} item{'s' if len(low_stock)!=1 else ''} need restocking")
    t2.setStyleSheet("color: #FFFFFF; font-size: 16px; font-weight: bold; background: transparent;")
    title_col.addWidget(t1)
    title_col.addWidget(t2)
    b_lay.addLayout(title_col)
    b_lay.addStretch()
    lay.addWidget(banner)

    tbl = QTableWidget()
    tbl.setColumnCount(5)
    tbl.setHorizontalHeaderLabels(["Product", "Brand", "Category", "Stock", "Min Level"])
    tbl.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
    tbl.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
    tbl.verticalHeader().setVisible(False)
    tbl.setAlternatingRowColors(True)
    tbl.setStyleSheet("""
        QTableWidget { background:#FFFFFF; alternate-background-color:#FFFBEB;
            gridline-color:#FDE68A; border:1px solid #FDE68A;
            border-radius:8px; color:#1A2B4A; }
        QTableWidget::item { padding:6px 10px; border:none; }
        QHeaderView::section { background:#FFFBEB; color:#D97706;
            font-weight:bold; font-size:11px; border:none;
            border-bottom:2px solid #D97706; padding:6px 10px; }
    """)
    tbl.setRowCount(len(low_stock))
    for row, p in enumerate(low_stock):
        tbl.setItem(row, 0, QTableWidgetItem(p.name))
        tbl.setItem(row, 1, QTableWidgetItem(p.brand or "—"))
        tbl.setItem(row, 2, QTableWidgetItem(p.category or "—"))
        s_item = QTableWidgetItem(str(p.stock_quantity))
        s_item.setForeground(QColor("#DC2626"))
        s_item.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        tbl.setItem(row, 3, s_item)
        r_item = QTableWidgetItem(str(p.reorder_level))
        r_item.setForeground(QColor("#D97706"))
        tbl.setItem(row, 4, r_item)
    lay.addWidget(tbl)

    btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
    btns.setStyleSheet("""
        QPushButton { background:#D97706; color:white; border:none;
            border-radius:8px; padding:6px 20px; font-weight:bold; }
        QPushButton:hover { background:#F59E0B; }
    """)
    btns.rejected.connect(dlg.accept)
    lay.addWidget(btns)
    dlg.exec()


def _show_repair_jobs_detail(parent, jobs):
    """Popup listing all active repair jobs."""
    dlg = QDialog(parent)
    dlg.setWindowTitle("Active Repair Jobs ")
    dlg.setMinimumSize(560, 360)
    dlg.setStyleSheet("QDialog { background: #F0F4F8; }")
    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(20, 20, 20, 16)
    lay.setSpacing(12)

    # Header
    banner = QFrame()
    banner.setStyleSheet("""
        QFrame {
            background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 #0369A1, stop:1 #3CA0DC);
            border-radius: 12px;
        }
    """)
    b_lay = QHBoxLayout(banner)
    b_lay.setContentsMargins(18, 14, 18, 14)
    ico = QLabel()
    ico.setPixmap(qta.icon("fa5s.tools", color="white").pixmap(QSize(28, 28)))
    ico.setStyleSheet("background: transparent;")
    b_lay.addWidget(ico)
    b_lay.addSpacing(10)
    title_col = QVBoxLayout()
    title_col.setSpacing(2)
    t1 = QLabel("Active Repair Jobs")
    t1.setStyleSheet("color: #BAE6FD; font-size: 11px; font-weight: bold; background: transparent;")
    t2 = QLabel(f"{len(jobs)} job{'s' if len(jobs)!=1 else ''} pending or in progress")
    t2.setStyleSheet("color: #FFFFFF; font-size: 16px; font-weight: bold; background: transparent;")
    title_col.addWidget(t1)
    title_col.addWidget(t2)
    b_lay.addLayout(title_col)
    b_lay.addStretch()
    lay.addWidget(banner)

    tbl = QTableWidget()
    tbl.setColumnCount(5)
    tbl.setHorizontalHeaderLabels(["Job #", "Device", "Technician", "Status", "Date In"])
    tbl.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
    tbl.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
    tbl.verticalHeader().setVisible(False)
    tbl.setAlternatingRowColors(True)
    tbl.setStyleSheet("""
        QTableWidget { background:#FFFFFF; alternate-background-color:#F0F9FF;
            gridline-color:#E0F2FE; border:1px solid #BAE6FD;
            border-radius:8px; color:#1A2B4A; }
        QTableWidget::item { padding:6px 10px; border:none; }
        QHeaderView::section { background:#F0F9FF; color:#0369A1;
            font-weight:bold; font-size:11px; border:none;
            border-bottom:2px solid #3CA0DC; padding:6px 10px; }
    """)
    tbl.setRowCount(len(jobs))
    for row, j in enumerate(jobs):
        tbl.setItem(row, 0, QTableWidgetItem(f"#{j.id:04d}"))
        tbl.setItem(row, 1, QTableWidgetItem(j.device_description or ""))
        tbl.setItem(row, 2, QTableWidgetItem(j.technician or "—"))
        st = QTableWidgetItem(j.status)
        st.setForeground(QColor(_STATUS_COLORS.get(j.status, "#64748B")))
        st.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        tbl.setItem(row, 3, st)
        date_str = j.date_in.strftime("%b %d, %Y") if j.date_in else "—"
        tbl.setItem(row, 4, QTableWidgetItem(date_str))
    lay.addWidget(tbl)

    btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
    btns.setStyleSheet("""
        QPushButton { background:#3CA0DC; color:white; border:none;
            border-radius:8px; padding:6px 20px; font-weight:bold; }
        QPushButton:hover { background:#29ABE2; }
    """)
    btns.rejected.connect(dlg.accept)
    lay.addWidget(btns)
    dlg.exec()


# ─────────────────────────────────────────────────────────────────────────────
# Bar/Donut detail popups
# ─────────────────────────────────────────────────────────────────────────────

def _show_bar_detail(parent, label: str, value: float):
    """Small popup showing daily sales info when a bar is clicked."""
    dlg = QDialog(parent)
    dlg.setWindowTitle(f"Sales Detail — {label}")
    dlg.setFixedSize(340, 200)
    dlg.setStyleSheet("QDialog { background: #F0F4F8; }")

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(24, 24, 24, 16)
    lay.setSpacing(14)

    # Banner
    banner = QFrame()
    banner.setStyleSheet("""
        QFrame {
            background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 #1565C0, stop:1 #29ABE2);
            border-radius: 12px;
        }
    """)
    b_lay = QVBoxLayout(banner)
    b_lay.setContentsMargins(16, 14, 16, 14)
    b_lay.setSpacing(2)

    day_lbl = QLabel(label)
    day_lbl.setStyleSheet("color: #BFDBFE; font-size: 11px; font-weight: bold; background: transparent;")
    val_lbl = QLabel(f"₱{value:,.2f}")
    val_lbl.setStyleSheet("color: #FFFFFF; font-size: 22px; font-weight: bold; background: transparent;")
    sub_lbl = QLabel("Total Sales")
    sub_lbl.setStyleSheet("color: #93C5FD; font-size: 10px; background: transparent;")

    b_lay.addWidget(day_lbl)
    b_lay.addWidget(val_lbl)
    b_lay.addWidget(sub_lbl)
    lay.addWidget(banner)

    btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
    btns.setStyleSheet("""
        QPushButton {
            background: #1565C0; color: white; border: none;
            border-radius: 8px; padding: 6px 20px; font-weight: bold;
        }
        QPushButton:hover { background: #29ABE2; }
    """)
    btns.rejected.connect(dlg.accept)
    lay.addWidget(btns)
    dlg.exec()


def _show_donut_detail(parent, status: str, count: int, jobs):
    """Popup listing jobs for the clicked status wedge."""
    dlg = QDialog(parent)
    dlg.setWindowTitle(f"Service Jobs — {status}")
    dlg.setMinimumSize(480, 320)
    dlg.setStyleSheet("QDialog { background: #F0F4F8; }")

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(20, 20, 20, 16)
    lay.setSpacing(12)

    color = _STATUS_COLORS.get(status, "#64748B")

    # Header
    hdr = QFrame()
    hdr.setStyleSheet(f"""
        QFrame {{
            background: {color}18;
            border-left: 4px solid {color};
            border-radius: 8px;
        }}
    """)
    h_lay = QHBoxLayout(hdr)
    h_lay.setContentsMargins(14, 10, 14, 10)
    ttl = QLabel(f"{status}  ·  {count} job{'s' if count != 1 else ''}")
    ttl.setStyleSheet(f"color: {color}; font-size: 14px; font-weight: bold; background: transparent;")
    h_lay.addWidget(ttl)
    lay.addWidget(hdr)

    # Table
    tbl = QTableWidget()
    tbl.setColumnCount(4)
    tbl.setHorizontalHeaderLabels(["Job #", "Device", "Technician", "Date In"])
    tbl.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
    tbl.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
    tbl.verticalHeader().setVisible(False)
    tbl.setAlternatingRowColors(True)
    tbl.setStyleSheet(f"""
        QTableWidget {{
            background: #FFFFFF; alternate-background-color: #F8FAFC;
            gridline-color: #E2E8F0; border: 1px solid #E2E8F0;
            border-radius: 8px; color: #1A2B4A;
        }}
        QTableWidget::item {{ padding: 6px 10px; border: none; }}
        QHeaderView::section {{
            background: #F1F5F9; color: {color};
            font-weight: bold; font-size: 11px;
            border: none; border-bottom: 2px solid {color};
            padding: 6px 10px;
        }}
    """)

    filtered = [j for j in jobs if j.status == status]
    tbl.setRowCount(len(filtered))
    for row, j in enumerate(filtered):
        tbl.setItem(row, 0, QTableWidgetItem(f"#{j.id:04d}"))
        tbl.setItem(row, 1, QTableWidgetItem(j.device_description or ""))
        tbl.setItem(row, 2, QTableWidgetItem(j.technician or "—"))
        date_str = j.date_in.strftime("%b %d, %Y") if j.date_in else "—"
        tbl.setItem(row, 3, QTableWidgetItem(date_str))

    lay.addWidget(tbl)

    btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
    btns.setStyleSheet("""
        QPushButton {
            background: #1565C0; color: white; border: none;
            border-radius: 8px; padding: 6px 20px; font-weight: bold;
        }
        QPushButton:hover { background: #29ABE2; }
    """)
    btns.rejected.connect(dlg.accept)
    lay.addWidget(btns)
    dlg.exec()


# ─────────────────────────────────────────────────────────────────────────────
# Clickable stat card
# ─────────────────────────────────────────────────────────────────────────────

class ClickableCard(QFrame):
    """A stat card QFrame that emits clicked() when pressed."""
    clicked = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)

    def enterEvent(self, event):
        self.setStyleSheet(self.styleSheet().replace(
            "border: 1px solid #E2E8F0",
            "border: 1px solid #93C5FD"
        ))
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.setStyleSheet(self.styleSheet().replace(
            "border: 1px solid #93C5FD",
            "border: 1px solid #E2E8F0"
        ))
        super().leaveEvent(event)


def _stat_card(icon: str, title: str, value: str, subtitle: str,
               color: str, on_click=None) -> ClickableCard:
    card = ClickableCard()
    card.setObjectName("statCard")
    card.setStyleSheet(f"""
        QFrame#statCard {{
            background: #FFFFFF;
            border-radius: 14px;
            border: 1px solid #E2E8F0;
            border-left: 4px solid {color};
        }}
    """)
    layout = QHBoxLayout(card)
    layout.setContentsMargins(18, 16, 18, 16)
    layout.setSpacing(16)

    icon_lbl = QLabel()
    icon_lbl.setFixedSize(50, 50)
    icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
    icon_lbl.setPixmap(qta.icon(icon, color=color).pixmap(QSize(24, 24)))
    icon_lbl.setStyleSheet(f"""
        background: {color}22;
        border-radius: 25px;
        border: 2px solid {color}55;
    """)
    layout.addWidget(icon_lbl)

    text_col = QVBoxLayout()
    text_col.setSpacing(3)

    val_lbl = QLabel(value)
    val_lbl.setStyleSheet(
        f"font-size: 24px; font-weight: bold; color: {color}; background: transparent;"
    )
    title_lbl = QLabel(title.upper())
    title_lbl.setStyleSheet(
        "font-size: 10px; color: #64748B; font-weight: bold; "
        "letter-spacing: 1px; background: transparent;"
    )
    sub_lbl = QLabel(subtitle)
    sub_lbl.setStyleSheet("font-size: 10px; color: #94A3B8; background: transparent;")

    # Click hint
    hint_lbl = QLabel("🖱 Click for details")
    hint_lbl.setStyleSheet(
        f"font-size: 9px; color: {color}99; background: transparent; "
        "font-style: italic;"
    )

    text_col.addWidget(val_lbl)
    text_col.addWidget(title_lbl)
    text_col.addWidget(sub_lbl)
    text_col.addWidget(hint_lbl)
    layout.addLayout(text_col)
    layout.addStretch()

    if on_click:
        card.clicked.connect(on_click)
    return card


# ─────────────────────────────────────────────────────────────────────────────
# Clickable Sales Bar Chart
# ─────────────────────────────────────────────────────────────────────────────

class SalesBarChart(FigureCanvas):
    def __init__(self, parent_widget=None):
        self.fig = Figure(facecolor=_BG)
        super().__init__(self.fig)
        self.parent_widget = parent_widget
        self.setMinimumHeight(240)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.ax = self.fig.add_subplot(111)
        self._bars       = []
        self._labels     = []
        self._values     = []
        self._bar_colors = []
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

        # Connect mouse events
        self.mpl_connect("button_press_event",  self._on_click)
        self.mpl_connect("motion_notify_event", self._on_hover)

    def update_chart(self, labels, values):
        self._labels = labels
        self._values = values
        self.fig.clf()
        self.ax = self.fig.add_subplot(111)
        self.ax.set_facecolor(_BG)
        self.fig.patch.set_facecolor(_BG)

        max_v = max(values) if any(v > 0 for v in values) else 1
        self._bar_colors = ["#29ABE2" if v == max_v and v > 0 else "#0D2240" for v in values]

        x = range(len(labels))
        self._bars = self.ax.bar(
            x, values, color=self._bar_colors,
            width=0.6, zorder=3, edgecolor="#1A3056", linewidth=0.8
        )

        for bar, val in zip(self._bars, values):
            if val > 0:
                self.ax.text(
                    bar.get_x() + bar.get_width() / 2,
                    bar.get_height() + max_v * 0.015,
                    f"₱{val:,.0f}",
                    ha="center", va="bottom",
                    fontsize=7.5, color="#7EC8E3"
                )

        # Click hint
        self.ax.set_title("Sales — Last 7 Days",
                          color="#29ABE2", fontsize=10, fontweight="bold", pad=10)
        self.ax.set_xticks(list(x))
        self.ax.set_xticklabels(labels, fontsize=8.5, color=_TEXT)
        self.ax.tick_params(axis="y", colors=_TEXT, labelsize=8)
        self.ax.tick_params(axis="x", length=0)

        for spine in ["top", "right", "left"]:
            self.ax.spines[spine].set_visible(False)
        self.ax.spines["bottom"].set_color(_GRID)

        self.ax.yaxis.grid(True, color=_GRID, linestyle="--", alpha=0.4, zorder=0)
        self.ax.set_axisbelow(True)
        self.ax.set_ylim(bottom=0, top=max_v * 1.22)
        self.ax.set_ylabel("")
        self.fig.subplots_adjust(left=0.08, right=0.97, top=0.88, bottom=0.18)
        self.draw()

    def _bar_index_at(self, event):
        """Return the index of the bar the mouse is over, or -1."""
        if event.inaxes != self.ax:
            return -1
        for i, bar in enumerate(self._bars):
            if bar.contains(event)[0]:
                return i
        return -1

    def _on_click(self, event):
        idx = self._bar_index_at(event)
        if idx >= 0 and self._values[idx] > 0:
            _show_bar_detail(
                self.parent_widget,
                self._labels[idx],
                self._values[idx]
            )

    def _on_hover(self, event):
        """Highlight bar on hover."""
        if not self._bars:
            return
        idx = self._bar_index_at(event)
        changed = False
        for i, bar in enumerate(self._bars):
            new_color = "#4DD0FF" if i == idx else self._bar_colors[i]
            if bar.get_facecolor() != new_color:
                bar.set_facecolor(new_color)
                changed = True
        if changed:
            self.draw_idle()


# ─────────────────────────────────────────────────────────────────────────────
# Clickable Service Donut Chart
# ─────────────────────────────────────────────────────────────────────────────

class ServiceDonutChart(FigureCanvas):
    def __init__(self, parent_widget=None):
        self.fig = Figure(facecolor=_BG)
        super().__init__(self.fig)
        self.parent_widget = parent_widget
        self.setMinimumHeight(240)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.ax = self.fig.add_subplot(111)
        self._wedges     = []
        self._labels     = []
        self._sizes      = []
        self._all_jobs   = []
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

        self.mpl_connect("button_press_event",  self._on_click)
        self.mpl_connect("motion_notify_event", self._on_hover)

    def update_chart(self, status_counts: dict, all_jobs=None):
        self._all_jobs = all_jobs or []
        self.fig.clf()
        self.fig.patch.set_facecolor(_BG)
        self.ax = self.fig.add_subplot(111)
        self.ax.set_facecolor(_BG)

        self._labels = [k for k, v in status_counts.items() if v > 0]
        self._sizes  = [v for k, v in status_counts.items() if v > 0]
        colors       = [_STATUS_COLORS.get(l, "#94A3B8") for l in self._labels]

        self.ax.set_title("Service Jobs by Status",
                          color="#1565C0", fontsize=10, fontweight="bold", pad=10)

        if not self._sizes:
            self._wedges = []
            self.ax.text(0.5, 0.45, "No jobs yet",
                         ha="center", va="center",
                         color=_TEXT, fontsize=10, transform=self.ax.transAxes)
        else:
            total = sum(self._sizes)
            self._wedges, _ = self.ax.pie(
                self._sizes, colors=colors, startangle=90,
                wedgeprops=dict(width=0.46, edgecolor="#FFFFFF", linewidth=2)
            )
            self.ax.text(0, 0, f"{total}\nJobs",
                         ha="center", va="center",
                         color="#1A2B4A", fontsize=11, fontweight="bold")
            legend_labels = [f"{l}  ({s})" for l, s in zip(self._labels, self._sizes)]
            self.ax.legend(
                self._wedges, legend_labels,
                loc="center left", bbox_to_anchor=(1.02, 0.5),
                fontsize=8.5, frameon=False, labelcolor=_TEXT,
                handlelength=1.2, handleheight=1.2,
            )

        self.fig.subplots_adjust(left=0.02, right=0.62, top=0.88, bottom=0.06)
        self.draw()

    def _wedge_index_at(self, event):
        if event.inaxes != self.ax:
            return -1
        for i, w in enumerate(self._wedges):
            if w.contains(event)[0]:
                return i
        return -1

    def _on_click(self, event):
        idx = self._wedge_index_at(event)
        if idx >= 0:
            status = self._labels[idx]
            count  = self._sizes[idx]
            _show_donut_detail(
                self.parent_widget,
                status, count, self._all_jobs
            )

    def _on_hover(self, event):
        if not self._wedges:
            return
        idx = self._wedge_index_at(event)
        changed = False
        for i, w in enumerate(self._wedges):
            lbl   = self._labels[i]
            base  = _STATUS_COLORS.get(lbl, "#94A3B8")
            alpha = "DD" if i == idx else "FF"
            # Brighten hovered wedge slightly
            target_lw = 4 if i == idx else 2
            if w.get_linewidth() != target_lw:
                w.set_linewidth(target_lw)
                w.set_edgecolor("#FFFFFF" if i != idx else "#FFFFFFCC")
                changed = True
        if changed:
            self.draw_idle()


# ─────────────────────────────────────────────────────────────────────────────
# Section card helper
# ─────────────────────────────────────────────────────────────────────────────

def _section_card(title: str, dot_color: str, icon_name: str = None) -> tuple:
    frame  = QFrame()
    frame.setObjectName("card")
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(16, 14, 16, 14)
    layout.setSpacing(10)

    header = QHBoxLayout()
    if icon_name:
        dot = QLabel()
        dot.setPixmap(qta.icon(icon_name, color=dot_color).pixmap(QSize(14, 14)))
        dot.setStyleSheet("background: transparent;")
    else:
        dot = QLabel("●")
        dot.setStyleSheet(f"color: {dot_color}; font-size: 9px; background: transparent;")
    lbl = QLabel(title)
    lbl.setStyleSheet(f"font-weight: bold; color: {dot_color}; font-size: 13px; background: transparent;")
    header.addWidget(dot)
    header.addSpacing(4)
    header.addWidget(lbl)
    header.addStretch()
    layout.addLayout(header)

    sep = QFrame()
    sep.setFixedHeight(1)
    sep.setStyleSheet(
        f"background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
        f"stop:0 {dot_color}55, stop:1 transparent); border: none;"
    )
    layout.addWidget(sep)
    return frame, layout


# ─────────────────────────────────────────────────────────────────────────────
# Dashboard Page
# ─────────────────────────────────────────────────────────────────────────────

class DashboardPage(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self._all_jobs = []
        self._build_ui()

    def _build_ui(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        container = QWidget()
        scroll.setWidget(container)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        outer.addWidget(scroll)

        layout = QVBoxLayout(container)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(20)

        # ── Branded page header ──────────────────────────────
        header_frame = QFrame()
        header_frame.setObjectName("pageHeader")
        header_frame.setStyleSheet(
            "QFrame#pageHeader {"
            "background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            "stop:0 #EFF6FF, stop:1 #F0F4F8);"
            "border-radius: 12px; border: 1px solid #BFDBFE;"
            "}"
        )
        header_h = QHBoxLayout(header_frame)
        header_h.setContentsMargins(20, 14, 20, 14)

        title_lbl = QLabel("Dashboard")
        title_lbl.setStyleSheet(
            "font-size: 22px; font-weight: bold; color: #1A2B4A; "
            "background: transparent; letter-spacing: 1px;"
        )
        header_h.addWidget(title_lbl)
        header_h.addStretch()

        date_lbl = QLabel(datetime.now().strftime("%A, %B %d, %Y"))
        date_lbl.setStyleSheet(
            "font-size: 12px; color: #1565C0; background: transparent; font-weight: 500;"
        )
        header_h.addWidget(date_lbl)
        layout.addWidget(header_frame)

        # ── Thin accent divider ──────────────────────────────
        sep = QFrame()
        sep.setFixedHeight(2)
        sep.setStyleSheet(
            "background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            "stop:0 #1565C0, stop:0.5 #29ABE2, stop:1 #F0F4F8);"
            "border: none; border-radius: 1px;"
        )
        layout.addWidget(sep)

        # ── Stat cards ───────────────────────────────────────
        self.stats_grid = QGridLayout()
        self.stats_grid.setSpacing(14)
        layout.addLayout(self.stats_grid)

        # ── Charts row ───────────────────────────────────────
        charts_row = QHBoxLayout()
        charts_row.setSpacing(14)

        if self.user.role != "technician":
            sales_frame = QFrame()
            sales_frame.setObjectName("card")
            sales_frame.setMinimumHeight(280)
            sales_layout = QVBoxLayout(sales_frame)
            sales_layout.setContentsMargins(16, 16, 16, 12)
            self.sales_chart = SalesBarChart(parent_widget=self)
            sales_layout.addWidget(self.sales_chart)
            charts_row.addWidget(sales_frame, 3)

        svc_frame = QFrame()
        svc_frame.setObjectName("card")
        svc_frame.setMinimumHeight(280)
        svc_layout = QVBoxLayout(svc_frame)
        svc_layout.setContentsMargins(16, 16, 16, 12)
        self.svc_chart = ServiceDonutChart(parent_widget=self)
        svc_layout.addWidget(self.svc_chart)
        # Give donut full width if no sales chart
        charts_row.addWidget(svc_frame, 2 if self.user.role != "technician" else 1)

        layout.addLayout(charts_row)

        # ── Bottom tables ────────────────────────────────────
        tables_row = QHBoxLayout()
        tables_row.setSpacing(14)

        if self.user.role != "technician":
            ls_frame, ls_layout = _section_card("Low Stock Alerts", "#FAB005", "fa5s.exclamation-triangle")
            self.low_stock_table = QTableWidget()
            self.low_stock_table.setColumnCount(4)
            self.low_stock_table.setHorizontalHeaderLabels(["Product", "Brand", "Stock", "Min Level"])
            self.low_stock_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
            self.low_stock_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
            self.low_stock_table.setFixedHeight(210)
            self.low_stock_table.verticalHeader().setVisible(False)
            ls_layout.addWidget(self.low_stock_table)
            tables_row.addWidget(ls_frame, 1)

        pj_frame, pj_layout = _section_card("Active Service Jobs", "#3CA0DC", "fa5s.tools")
        self.jobs_table = QTableWidget()
        self.jobs_table.setColumnCount(4)
        self.jobs_table.setHorizontalHeaderLabels(["Job #", "Device", "Technician", "Status"])
        self.jobs_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.jobs_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        # Give jobs table more height if technician (since top chart is now missing)
        self.jobs_table.setFixedHeight(210 if self.user.role != "technician" else 300)
        self.jobs_table.verticalHeader().setVisible(False)
        pj_layout.addWidget(self.jobs_table)
        
        # Make the active jobs table take up full width for technician
        tables_row.addWidget(pj_frame, 1)

        layout.addLayout(tables_row)
        layout.addStretch()
        self.refresh()

    def refresh(self):
        stats         = get_dashboard_stats()
        low_stock     = get_low_stock_products()
        active_jobs   = get_active_service_jobs()
        status_counts = get_service_job_status_counts()
        self._all_jobs = active_jobs

        # Fetch today's transactions for the stat card popups
        from controllers.pos_controller import get_today_transactions
        today_txns = get_today_transactions()

        # Stat cards
        for i in reversed(range(self.stats_grid.count())):
            w = self.stats_grid.itemAt(i).widget()
            if w:
                w.setParent(None)

        if self.user.role != "technician":
            cards = [
                (
                    "fa5s.money-bill-wave", "Today's Sales",
                    f"₱{stats['today_sales']:,.2f}", "Total revenue today", "#37B24D",
                    lambda: _show_today_sales_detail(self, today_txns)
                ),
                (
                    "fa5s.receipt", "Transactions",
                    str(stats['txn_count']), "Sales completed today", "#8CC8F0",
                    lambda: _show_today_sales_detail(self, today_txns)
                ),
                (
                    "fa5s.exclamation-triangle", "Low Stock Items",
                    str(len(low_stock)), "Items need restocking", "#FAB005",
                    lambda: _show_low_stock_detail(self, low_stock)
                ),
                (
                    "fa5s.tools", "Active Repair Jobs",
                    str(len(active_jobs)), "Pending or in progress", "#3CA0DC",
                    lambda: _show_repair_jobs_detail(self, active_jobs)
                ),
            ]
        else:
            # Technician specific cards
            from controllers.service_controller import get_all_service_jobs
            all_jobs = get_all_service_jobs()
            today = datetime.now().date()
            overdue_count = len([j for j in all_jobs if j.status in ("Pending", "In Progress") and j.date_in.date() < today])
            pending_count = len([j for j in all_jobs if j.status == "Pending"])
            in_prog_count = len([j for j in all_jobs if j.status == "In Progress"])
            completed_count = len([j for j in all_jobs if j.status in ("Completed", "Released")])
            
            # Helper to show jobs table based on a condition filter
            def _filter_jobs_cb(condition_filter, title_suffix):
                jobs = [j for j in all_jobs if condition_filter(j)]
                _show_repair_jobs_detail(self, jobs)  # Reuse existing popup which is generic enough
                
            cards = [
                (
                    "fa5s.clipboard-list", "Pending Jobs",
                    str(pending_count), "Not yet started", "#FAB005",
                    lambda: _filter_jobs_cb(lambda j: j.status == "Pending", "Pending")
                ),
                (
                    "fa5s.tools", "In Progress",
                    str(in_prog_count), "Currently being repaired", "#29ABE2",
                    lambda: _filter_jobs_cb(lambda j: j.status == "In Progress", "In Progress")
                ),
                (
                    "fa5s.check-circle", "Completed Jobs",
                    str(completed_count), "Total finished repairs", "#37B24D",
                    lambda: _filter_jobs_cb(lambda j: j.status in ("Completed", "Released"), "Completed")
                ),
                (
                    "fa5s.exclamation-circle", "Overdue Jobs",
                    str(overdue_count), "Pending jobs from previous days", "#DC2626",
                    lambda: _filter_jobs_cb(lambda j: j.status in ("Pending", "In Progress") and j.date_in.date() < today, "Overdue")
                ),
            ]
        for col, (icon, title, value, sub, color, cb) in enumerate(cards):
            self.stats_grid.addWidget(
                _stat_card(icon, title, value, sub, color, on_click=cb), 0, col
            )

        # Sales bar chart
        if self.user.role != "technician":
            self.sales_chart.update_chart(stats["chart_labels"], stats["chart_values"])

        # Service donut — pass all jobs so the detail popup can filter them
        self.svc_chart.update_chart(status_counts, all_jobs=active_jobs)

        # Low stock table
        if self.user.role != "technician":
            self.low_stock_table.setRowCount(len(low_stock))
            for row, p in enumerate(low_stock):
                self.low_stock_table.setItem(row, 0, QTableWidgetItem(p.name))
                self.low_stock_table.setItem(row, 1, QTableWidgetItem(p.brand or ""))
                s_item = QTableWidgetItem(str(p.stock_quantity))
                s_item.setForeground(QColor("#FF6B6B"))
                s_item.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
                self.low_stock_table.setItem(row, 2, s_item)
                r_item = QTableWidgetItem(str(p.reorder_level))
                r_item.setForeground(QColor("#FAB005"))
                self.low_stock_table.setItem(row, 3, r_item)

        # Active jobs table
        self.jobs_table.setRowCount(len(active_jobs))
        for row, j in enumerate(active_jobs):
            self.jobs_table.setItem(row, 0, QTableWidgetItem(f"#{j.id:04d}"))
            self.jobs_table.setItem(row, 1, QTableWidgetItem(j.device_description or ""))
            self.jobs_table.setItem(row, 2, QTableWidgetItem(j.technician or "—"))
            st_item = QTableWidgetItem(j.status)
            st_item.setForeground(QColor(_STATUS_COLORS.get(j.status, "#ECEFF4")))
            st_item.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            self.jobs_table.setItem(row, 3, st_item)
