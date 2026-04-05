from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QMessageBox, QDialog, QFormLayout, QDialogButtonBox,
    QAbstractItemView
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont, QColor
import qtawesome as qta
from controllers.customer_controller import (
    get_all_customers, add_customer, update_customer,
    delete_customer, search_customers
)
from controllers.pos_controller import get_transactions_by_customer, get_transaction_with_items


class CustomerHistoryDialog(QDialog):
    """Shows all transactions for a specific customer."""

    def __init__(self, customer, parent=None):
        super().__init__(parent)
        self.customer = customer
        self.setWindowTitle(f"Purchase History — {customer.name}")
        self.setMinimumSize(560, 400)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 16)
        layout.setSpacing(10)

        info = QLabel(f"Customer: {customer.name}   |   Phone: {customer.phone or '—'}")
        info.setStyleSheet("color: #1565C0; font-size: 11px; font-weight: 600;")
        layout.addWidget(info)

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["ID", "Date & Time", "Payment", "Items", "Total"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setColumnHidden(0, True)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.doubleClicked.connect(self._view_items)
        layout.addWidget(self.table)

        self._txns = get_transactions_by_customer(customer.id)
        self.table.setRowCount(len(self._txns))
        total_spent = 0.0
        for row, t in enumerate(self._txns):
            self.table.setItem(row, 0, QTableWidgetItem(str(t.id)))
            self.table.setItem(row, 1, QTableWidgetItem(
                t.date.strftime("%m/%d/%Y  %I:%M %p")))
            self.table.setItem(row, 2, QTableWidgetItem(t.payment_method))
            _, items = get_transaction_with_items(t.id)
            item_count = QTableWidgetItem(str(len(items)))
            item_count.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 3, item_count)
            total_item = QTableWidgetItem(f"₱{t.total_amount:,.2f}")
            total_item.setForeground(QColor("#16A34A"))
            self.table.setItem(row, 4, total_item)
            total_spent += t.total_amount

        summary_row = QHBoxLayout()
        summary_row.addStretch()
        summary_lbl = QLabel(
            f"{len(self._txns)} transaction(s)   |   Total Spent: ₱{total_spent:,.2f}")
        summary_lbl.setStyleSheet("color: #1565C0; font-size: 11px; font-weight: 600;")
        summary_row.addWidget(summary_lbl)
        layout.addLayout(summary_row)

        hint = QLabel("Double-click a row to view itemized details.")
        hint.setStyleSheet("color: #94A3B8; font-size: 10px; font-style: italic;")
        layout.addWidget(hint)

        close_btn = QPushButton("Close")
        close_btn.setFixedHeight(36)
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)

    def _view_items(self):
        row = self.table.currentRow()
        if row < 0:
            return
        txn_id = int(self.table.item(row, 0).text())
        txn, items = get_transaction_with_items(txn_id)
        if not txn:
            return
        from View.transaction_history_page import TransactionItemsDialog
        dlg = TransactionItemsDialog(txn, items, self.customer.name, parent=self)
        dlg.exec()


class CustomerDialog(QDialog):
    def __init__(self, customer=None, parent=None):
        super().__init__(parent)
        self.customer = customer
        self.setWindowTitle("Edit Customer" if customer else "Add Customer")
        self.setMinimumWidth(380)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        form = QFormLayout()
        form.setSpacing(10)

        self.name = QLineEdit()
        self.name.setFixedHeight(36)
        self.phone = QLineEdit()
        self.phone.setFixedHeight(36)
        self.email = QLineEdit()
        self.email.setFixedHeight(36)
        self.address = QLineEdit()
        self.address.setFixedHeight(36)

        form.addRow("Name *:", self.name)
        form.addRow("Phone:", self.phone)
        form.addRow("Email:", self.email)
        form.addRow("Address:", self.address)
        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._validate)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        if self.customer:
            self.name.setText(self.customer.name)
            self.phone.setText(self.customer.phone or "")
            self.email.setText(self.customer.email or "")
            self.address.setText(self.customer.address or "")

    def _validate(self):
        if not self.name.text().strip():
            QMessageBox.warning(self, "Required", "Customer name is required.")
            return
        email = self.email.text().strip()
        if email and ("@" not in email or "." not in email.split("@")[-1]):
            QMessageBox.warning(self, "Invalid Email", "Please enter a valid email address.")
            return
        self.accept()

    def get_data(self):
        return {
            "name": self.name.text().strip(),
            "phone": self.phone.text().strip(),
            "email": self.email.text().strip(),
            "address": self.address.text().strip(),
        }


class CustomersPage(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self._build_ui()
        self.load_customers()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)

        header = QHBoxLayout()
        lbl = QLabel("Customers")
        lbl.setObjectName("sectionTitle")
        lbl.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        header.addWidget(lbl)
        header.addStretch()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search customers…")
        self.search_input.setFixedWidth(260)
        self.search_input.setFixedHeight(36)
        self.search_input.textChanged.connect(self._on_search)
        header.addWidget(self.search_input)

        add_btn = QPushButton("  Add Customer")
        add_btn.setIcon(qta.icon('fa5s.user-plus', color='white'))
        add_btn.setIconSize(QSize(13, 13))
        add_btn.setFixedHeight(36)
        add_btn.setObjectName("successBtn")
        add_btn.clicked.connect(self._add_customer)
        header.addWidget(add_btn)
        layout.addLayout(header)

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["ID", "Name", "Phone", "Email", "Address"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setColumnHidden(0, True)
        self.table.doubleClicked.connect(self._edit_customer)
        layout.addWidget(self.table)

        btn_row = QHBoxLayout()
        edit_btn = QPushButton("  Edit Selected")
        edit_btn.setIcon(qta.icon('fa5s.edit', color='white'))
        edit_btn.setIconSize(QSize(13, 13))
        edit_btn.setFixedHeight(36)
        edit_btn.clicked.connect(self._edit_customer)
        del_btn = QPushButton("  Delete Selected")
        del_btn.setIcon(qta.icon('fa5s.trash-alt', color='white'))
        del_btn.setIconSize(QSize(13, 13))
        del_btn.setObjectName("dangerBtn")
        del_btn.setFixedHeight(36)
        del_btn.clicked.connect(self._delete_customer)
        hist_btn = QPushButton("  Purchase History")
        hist_btn.setIcon(qta.icon('fa5s.history', color='white'))
        hist_btn.setIconSize(QSize(13, 13))
        hist_btn.setFixedHeight(36)
        hist_btn.clicked.connect(self._show_history)
        btn_row.addWidget(edit_btn)
        btn_row.addWidget(del_btn)
        btn_row.addWidget(hist_btn)
        btn_row.addStretch()
        layout.addLayout(btn_row)

    def refresh(self):
        self.load_customers()

    def load_customers(self, customers=None):
        if customers is None:
            customers = get_all_customers()
        self.table.setRowCount(len(customers))
        for row, c in enumerate(customers):
            self.table.setItem(row, 0, QTableWidgetItem(str(c.id)))
            self.table.setItem(row, 1, QTableWidgetItem(c.name))
            self.table.setItem(row, 2, QTableWidgetItem(c.phone or ""))
            self.table.setItem(row, 3, QTableWidgetItem(c.email or ""))
            self.table.setItem(row, 4, QTableWidgetItem(c.address or ""))

    def _on_search(self, text):
        if text.strip():
            self.load_customers(search_customers(text.strip()))
        else:
            self.load_customers()

    def _add_customer(self):
        dlg = CustomerDialog(parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            d = dlg.get_data()
            try:
                add_customer(d["name"], d["phone"], d["email"], d["address"])
                self.load_customers()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def _edit_customer(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, "Select", "Please select a customer.")
            return
        customer_id = int(self.table.item(row, 0).text())
        from controllers.customer_controller import get_customer_by_id
        customer = get_customer_by_id(customer_id)
        dlg = CustomerDialog(customer=customer, parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            try:
                update_customer(customer_id, dlg.get_data())
                self.load_customers()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def _delete_customer(self):
        row = self.table.currentRow()
        if row < 0:
            return
        name = self.table.item(row, 1).text()
        reply = QMessageBox.question(
            self, "Confirm", f"Delete customer '{name}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            customer_id = int(self.table.item(row, 0).text())
            delete_customer(customer_id)
            self.load_customers()

    def _show_history(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, "Select", "Please select a customer first.")
            return
        customer_id = int(self.table.item(row, 0).text())
        from controllers.customer_controller import get_customer_by_id
        customer = get_customer_by_id(customer_id)
        if not customer:
            return
        CustomerHistoryDialog(customer, parent=self).exec()
