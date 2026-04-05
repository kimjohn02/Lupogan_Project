from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QComboBox,
    QHeaderView, QMessageBox, QDialog, QFormLayout,
    QDoubleSpinBox, QSpinBox, QTextEdit, QDialogButtonBox,
    QAbstractItemView, QInputDialog
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont, QColor
import qtawesome as qta
from controllers.inventory_controller import (
    get_all_products, search_products, add_product,
    update_product, delete_product
)


CATEGORIES = [
    "CPU", "Motherboard", "RAM", "GPU", "Storage",
    "PSU", "Cooling", "Case", "Monitor", "Peripherals",
    "Networking", "Cables & Accessories", "Laptop Parts", "Other"
]


class ProductDialog(QDialog):
    def __init__(self, product=None, parent=None):
        super().__init__(parent)
        self.product = product
        self.setWindowTitle("Edit Product" if product else "Add Product")
        self.setMinimumWidth(420)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        form = QFormLayout()
        form.setSpacing(10)

        self.name = QLineEdit()
        self.name.setFixedHeight(36)
        self.category = QComboBox()
        self.category.addItems(CATEGORIES)
        self.brand = QLineEdit()
        self.brand.setFixedHeight(36)
        self.barcode = QLineEdit()
        self.barcode.setFixedHeight(36)
        self.price = QDoubleSpinBox()
        self.price.setRange(0, 9999999)
        self.price.setPrefix("₱ ")
        self.price.setFixedHeight(36)
        self.stock = QSpinBox()
        self.stock.setRange(0, 99999)
        self.stock.setFixedHeight(36)
        self.reorder = QSpinBox()
        self.reorder.setRange(0, 9999)
        self.reorder.setValue(5)
        self.reorder.setFixedHeight(36)
        self.description = QTextEdit()
        self.description.setFixedHeight(70)

        form.addRow("Name *:", self.name)
        form.addRow("Category *:", self.category)
        form.addRow("Brand:", self.brand)
        form.addRow("Barcode:", self.barcode)
        form.addRow("Price *:", self.price)
        form.addRow("Stock Qty:", self.stock)
        form.addRow("Reorder Level:", self.reorder)
        form.addRow("Description:", self.description)
        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._validate)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        if self.product:
            self.name.setText(self.product.name)
            idx = self.category.findText(self.product.category)
            if idx >= 0:
                self.category.setCurrentIndex(idx)
            self.brand.setText(self.product.brand or "")
            self.barcode.setText(self.product.barcode or "")
            self.price.setValue(self.product.price)
            self.stock.setValue(self.product.stock_quantity)
            self.reorder.setValue(self.product.reorder_level)
            self.description.setPlainText(self.product.description or "")

    def _validate(self):
        if not self.name.text().strip():
            QMessageBox.warning(self, "Required", "Product name is required.")
            return
        self.accept()

    def get_data(self):
        return {
            "name": self.name.text().strip(),
            "category": self.category.currentText(),
            "brand": self.brand.text().strip() or None,
            "barcode": self.barcode.text().strip() or None,
            "price": self.price.value(),
            "stock_quantity": self.stock.value(),
            "reorder_level": self.reorder.value(),
            "description": self.description.toPlainText().strip() or None,
        }


class InventoryPage(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self._build_ui()
        self.load_products()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)

        # Header
        header = QHBoxLayout()
        lbl = QLabel("Inventory Management")
        lbl.setObjectName("sectionTitle")
        lbl.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        header.addWidget(lbl)
        header.addStretch()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search products…")
        self.search_input.setFixedWidth(220)
        self.search_input.setFixedHeight(36)
        self.search_input.textChanged.connect(self._on_search)
        header.addWidget(self.search_input)

        self.cat_filter = QComboBox()
        self.cat_filter.addItem("All Categories", "all")
        for c in CATEGORIES:
            self.cat_filter.addItem(c, c)
        self.cat_filter.setFixedHeight(36)
        self.cat_filter.setFixedWidth(160)
        self.cat_filter.currentIndexChanged.connect(self._apply_filter)
        header.addWidget(self.cat_filter)

        add_btn = QPushButton("  Add Product")
        add_btn.setIcon(qta.icon('fa5s.plus', color='white'))
        add_btn.setIconSize(QSize(13, 13))
        add_btn.setFixedHeight(36)
        add_btn.setObjectName("successBtn")
        add_btn.clicked.connect(self._add_product)
        header.addWidget(add_btn)
        layout.addLayout(header)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels(
            ["ID", "Name", "Category", "Brand", "Price", "Stock", "Reorder", "Barcode"]
        )
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setColumnHidden(0, True)
        self.table.doubleClicked.connect(self._edit_product)
        layout.addWidget(self.table)

        # Action buttons
        btn_row = QHBoxLayout()
        edit_btn = QPushButton("  Edit Selected")
        edit_btn.setIcon(qta.icon('fa5s.edit', color='white'))
        edit_btn.setIconSize(QSize(13, 13))
        edit_btn.setFixedHeight(36)
        edit_btn.clicked.connect(self._edit_product)
        adj_btn = QPushButton("  Adjust Stock")
        adj_btn.setIcon(qta.icon('fa5s.exchange-alt', color='white'))
        adj_btn.setIconSize(QSize(13, 13))
        adj_btn.setFixedHeight(36)
        adj_btn.clicked.connect(self._adjust_stock)
        del_btn = QPushButton("  Delete Selected")
        del_btn.setIcon(qta.icon('fa5s.trash-alt', color='white'))
        del_btn.setIconSize(QSize(13, 13))
        del_btn.setObjectName("dangerBtn")
        del_btn.setFixedHeight(36)
        del_btn.clicked.connect(self._delete_product)
        btn_row.addWidget(edit_btn)
        btn_row.addWidget(adj_btn)
        btn_row.addWidget(del_btn)
        btn_row.addStretch()
        layout.addLayout(btn_row)

    def refresh(self):
        self.load_products()

    def load_products(self, products=None):
        if products is None:
            products = get_all_products()
        self.table.setRowCount(len(products))
        for row, p in enumerate(products):
            self.table.setItem(row, 0, QTableWidgetItem(str(p.id)))
            self.table.setItem(row, 1, QTableWidgetItem(p.name))
            self.table.setItem(row, 2, QTableWidgetItem(p.category))
            self.table.setItem(row, 3, QTableWidgetItem(p.brand or ""))
            self.table.setItem(row, 4, QTableWidgetItem(f"₱{p.price:,.2f}"))
            stock_item = QTableWidgetItem(str(p.stock_quantity))
            if p.stock_quantity <= p.reorder_level:
                stock_item.setForeground(QColor("#FF6B6B"))
            self.table.setItem(row, 5, stock_item)
            self.table.setItem(row, 6, QTableWidgetItem(str(p.reorder_level)))
            self.table.setItem(row, 7, QTableWidgetItem(p.barcode or ""))

    def _apply_filter(self):
        self._on_search(self.search_input.text())

    def _on_search(self, text):
        products = search_products(text.strip()) if text.strip() else get_all_products()
        cat = self.cat_filter.currentData()
        if cat and cat != "all":
            products = [p for p in products if p.category == cat]
        self.load_products(products)

    def _add_product(self):
        dlg = ProductDialog(parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            try:
                add_product(dlg.get_data())
                self.load_products()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def _edit_product(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, "Select", "Please select a product to edit.")
            return
        product_id = int(self.table.item(row, 0).text())
        from controllers.inventory_controller import get_product_by_id
        product = get_product_by_id(product_id)
        dlg = ProductDialog(product=product, parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            try:
                update_product(product_id, dlg.get_data())
                self.load_products()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def _delete_product(self):
        row = self.table.currentRow()
        if row < 0:
            return
        name = self.table.item(row, 1).text()
        reply = QMessageBox.question(
            self, "Confirm Delete",
            f"Delete '{name}'? This cannot be undone.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            product_id = int(self.table.item(row, 0).text())
            delete_product(product_id)
            self.load_products()

    def _adjust_stock(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, "Select", "Please select a product first.")
            return
        product_id = int(self.table.item(row, 0).text())
        name = self.table.item(row, 1).text()
        current = int(self.table.item(row, 5).text())
        delta, ok = QInputDialog.getInt(
            self, "Adjust Stock",
            f"{name}\nCurrent stock: {current}\n\n"
            "Enter quantity change\n(positive = add stock, negative = remove):",
            0, -current, 99999, 1
        )
        if ok and delta != 0:
            from controllers.inventory_controller import adjust_stock
            adjust_stock(product_id, delta)
            self.load_products()
