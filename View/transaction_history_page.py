from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QDateEdit,
    QMessageBox, QDialog, QAbstractItemView
)
from PyQt6.QtCore import Qt, QDate, QSize
from PyQt6.QtGui import QFont, QColor
import qtawesome as qta
from controllers.pos_controller import get_transactions_by_range, get_transaction_with_items
from controllers.customer_controller import get_all_customers


class TransactionItemsDialog(QDialog):
    """Shows the line items for a single transaction."""

    def __init__(self, txn, items, customer_name, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Transaction #{txn.id:06d} — Items")
        self.setMinimumWidth(520)
        self.setMinimumHeight(360)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        info = QLabel(
            f"Date: {txn.date.strftime('%m/%d/%Y  %I:%M %p')}   |   "
            f"Customer: {customer_name}   |   "
            f"Payment: {txn.payment_method}"
        )
        info.setStyleSheet("color: #1565C0; font-size: 11px; font-weight: 600;")
        layout.addWidget(info)

        table = QTableWidget()
        table.setColumnCount(4)
        table.setHorizontalHeaderLabels(["Product", "Qty", "Unit Price", "Subtotal"])
        table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setAlternatingRowColors(True)
        table.verticalHeader().setVisible(False)
        table.setRowCount(len(items))
        for row, item in enumerate(items):
            table.setItem(row, 0, QTableWidgetItem(item.product_name))
            qty_item = QTableWidgetItem(str(item.quantity))
            qty_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            table.setItem(row, 1, qty_item)
            table.setItem(row, 2, QTableWidgetItem(f"₱{item.unit_price:,.2f}"))
            sub_item = QTableWidgetItem(f"₱{item.subtotal:,.2f}")
            sub_item.setForeground(QColor("#16A34A"))
            table.setItem(row, 3, sub_item)
        layout.addWidget(table)

        # Totals summary
        totals_row = QHBoxLayout()
        totals_row.addStretch()
        if txn.discount and txn.discount > 0:
            totals_row.addWidget(QLabel(f"Subtotal: ₱{txn.subtotal:,.2f}   |   "
                                       f"Discount: ₱{txn.discount:,.2f}   |   "))
        total_lbl = QLabel(f"TOTAL: ₱{txn.total_amount:,.2f}")
        total_lbl.setStyleSheet(
            "font-size: 14px; font-weight: bold; color: #16A34A;")
        totals_row.addWidget(total_lbl)
        layout.addLayout(totals_row)

        close_btn = QPushButton("Close")
        close_btn.setFixedHeight(36)
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)


class TransactionHistoryPage(QWidget):
    def __init__(self):
        super().__init__()
        self._customers = {}
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        lbl = QLabel("Transaction History")
        lbl.setObjectName("sectionTitle")
        lbl.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        layout.addWidget(lbl)

        # Filter row
        filter_row = QHBoxLayout()
        filter_row.addWidget(QLabel("From:"))
        self.date_from = QDateEdit(QDate.currentDate().addDays(-30))
        self.date_from.setCalendarPopup(True)
        self.date_from.setFixedHeight(36)
        filter_row.addWidget(self.date_from)

        filter_row.addWidget(QLabel("To:"))
        self.date_to = QDateEdit(QDate.currentDate())
        self.date_to.setCalendarPopup(True)
        self.date_to.setFixedHeight(36)
        filter_row.addWidget(self.date_to)

        search_btn = QPushButton("  Search")
        search_btn.setIcon(qta.icon('fa5s.search', color='white'))
        search_btn.setIconSize(QSize(13, 13))
        search_btn.setFixedHeight(36)
        search_btn.clicked.connect(self._load)
        filter_row.addWidget(search_btn)

        all_btn = QPushButton("  All Time")
        all_btn.setIcon(qta.icon('fa5s.history', color='white'))
        all_btn.setIconSize(QSize(13, 13))
        all_btn.setFixedHeight(36)
        all_btn.clicked.connect(self._load_all)
        filter_row.addWidget(all_btn)

        filter_row.addStretch()
        layout.addLayout(filter_row)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(
            ["ID", "Txn #", "Date & Time", "Customer", "Payment", "Total", "Details"]
        )
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setColumnHidden(0, True)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.doubleClicked.connect(self._view_items)
        layout.addWidget(self.table)

        btn_row = QHBoxLayout()
        view_btn = QPushButton("  View Items")
        view_btn.setIcon(qta.icon('fa5s.list-ul', color='white'))
        view_btn.setIconSize(QSize(13, 13))
        view_btn.setFixedHeight(36)
        view_btn.clicked.connect(self._view_items)
        btn_row.addWidget(view_btn)
        btn_row.addStretch()
        self.lbl_summary = QLabel("")
        self.lbl_summary.setStyleSheet("color: #1565C0; font-size: 11px; font-weight: 600;")
        btn_row.addWidget(self.lbl_summary)
        layout.addLayout(btn_row)

        self._load()

    def refresh(self):
        self._customers = {c.id: c.name for c in get_all_customers()}
        self._load()

    def _load_all(self):
        self.date_from.setDate(QDate(2000, 1, 1))
        self.date_to.setDate(QDate.currentDate())
        self._load()

    def _load(self):
        self._customers = {c.id: c.name for c in get_all_customers()}
        start = self.date_from.date().toPyDate()
        end = self.date_to.date().toPyDate()
        txns = get_transactions_by_range(start, end)

        self.table.setRowCount(len(txns))
        total_rev = 0.0
        for row, t in enumerate(txns):
            self.table.setItem(row, 0, QTableWidgetItem(str(t.id)))
            self.table.setItem(row, 1, QTableWidgetItem(f"#{t.id:06d}"))
            self.table.setItem(row, 2, QTableWidgetItem(
                t.date.strftime("%m/%d/%Y  %I:%M %p")))
            cust = self._customers.get(t.customer_id, "Walk-in") if t.customer_id else "Walk-in"
            self.table.setItem(row, 3, QTableWidgetItem(cust))
            pay_item = QTableWidgetItem(t.payment_method)
            self.table.setItem(row, 4, pay_item)
            total_item = QTableWidgetItem(f"₱{t.total_amount:,.2f}")
            total_item.setForeground(QColor("#16A34A"))
            self.table.setItem(row, 5, total_item)
            hint = QTableWidgetItem("📋 Double-click to view")
            hint.setForeground(QColor("#1565C0"))
            hint.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 6, hint)
            total_rev += t.total_amount

        self.lbl_summary.setText(
            f"{len(txns)} transaction(s)   |   Total Revenue: ₱{total_rev:,.2f}"
        )

    def _view_items(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, "Select", "Please select a transaction first.")
            return
        txn_id = int(self.table.item(row, 0).text())
        txn, items = get_transaction_with_items(txn_id)
        if not txn:
            QMessageBox.warning(self, "Error", "Transaction not found.")
            return
        cust_name = self._customers.get(txn.customer_id, "Walk-in") if txn.customer_id else "Walk-in"
        dlg = TransactionItemsDialog(txn, items, cust_name, parent=self)
        dlg.exec()
