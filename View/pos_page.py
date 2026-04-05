from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QComboBox,
    QDoubleSpinBox, QFrame, QMessageBox, QHeaderView,
    QAbstractItemView
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont, QColor
import qtawesome as qta
from controllers.inventory_controller import search_products, get_all_products
from controllers.pos_controller import process_transaction, validate_cart_item
from View.receipt_dialog import ReceiptDialog, SaleCompleteDialog

# ── Light / White theme (matches app-wide palette) ──────────────────────
_PAGE_BG   = "#F0F4F8"
_CARD_BG   = "#FFFFFF"
_BORDER    = "#CBD5E1"
_TEXT_DARK = "#1A2B4A"
_TEXT_MUTE = "#64748B"
_ACCENT    = "#1565C0"
_GREEN     = "#16A34A"
_RED       = "#DC2626"

_CARD_STYLE = f"""
    QFrame#card {{
        background: {_CARD_BG};
        border-radius: 14px;
        border: 1.5px solid {_BORDER};
    }}
"""

_TABLE_STYLE = f"""
    QTableWidget {{
        background: {_CARD_BG};
        alternate-background-color: #F8FAFC;
        gridline-color: #E2E8F0;
        border: 1px solid {_BORDER};
        border-radius: 8px;
        color: {_TEXT_DARK};
        selection-background-color: {_ACCENT};
        selection-color: #FFFFFF;
    }}
    QTableWidget::item {{ padding: 6px 10px; border: none; color: {_TEXT_DARK}; }}
    QTableWidget::item:hover {{ background: #EFF6FF; }}
    QHeaderView::section {{
        background: #F1F5F9;
        color: {_ACCENT};
        font-weight: bold;
        font-size: 11px;
        border: none;
        border-bottom: 2px solid {_ACCENT};
        padding: 7px 10px;
    }}
    QScrollBar:vertical {{
        background: #F1F5F9; width: 8px; border-radius: 4px;
    }}
    QScrollBar::handle:vertical {{ background: #CBD5E1; border-radius: 4px; }}
    QScrollBar::handle:vertical:hover {{ background: {_ACCENT}; }}
"""

_INPUT_STYLE = f"""
    QLineEdit, QComboBox, QDoubleSpinBox {{
        background: #FFFFFF;
        border: 1.5px solid {_BORDER};
        border-radius: 8px;
        padding: 6px 10px;
        color: {_TEXT_DARK};
        font-size: 12px;
    }}
    QLineEdit:focus, QComboBox:focus, QDoubleSpinBox:focus {{
        border: 1.5px solid {_ACCENT};
        background: #EFF6FF;
    }}
    QComboBox::drop-down {{ border: none; padding-right: 8px; }}
    QComboBox QAbstractItemView {{
        background: #FFFFFF;
        color: {_TEXT_DARK};
        selection-background-color: {_ACCENT};
        selection-color: #FFFFFF;
        border: 1px solid {_BORDER};
    }}
"""


def _section_label(text: str) -> QLabel:
    lbl = QLabel(text)
    lbl.setStyleSheet(
        f"color: {_TEXT_MUTE}; font-size: 10px; font-weight: bold; "
        "letter-spacing: 1.2px; background: transparent;"
    )
    return lbl


def _divider() -> QFrame:
    line = QFrame()
    line.setFrameShape(QFrame.Shape.HLine)
    line.setStyleSheet(f"color: {_BORDER}; max-height: 1px; background: {_BORDER};")
    return line


class POSPage(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.cart = []
        self.setStyleSheet(f"POSPage {{ background: {_PAGE_BG}; }}")
        self._build_ui()

    def _build_ui(self):
        root = QHBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(16)

        # ── LEFT: product search ──────────────────────────────────────────
        left_card = QFrame()
        left_card.setObjectName("card")
        left_card.setStyleSheet(_CARD_STYLE)
        left_layout = QVBoxLayout(left_card)
        left_layout.setContentsMargins(20, 18, 20, 18)
        left_layout.setSpacing(12)

        # Header
        hdr = QHBoxLayout()
        title_lbl = QLabel("Point of Sale")
        title_lbl.setFont(QFont("Segoe UI", 17, QFont.Weight.Bold))
        title_lbl.setStyleSheet(f"color: {_ACCENT}; background: transparent; letter-spacing: 1px;")
        hdr.addWidget(title_lbl)
        hdr.addStretch()
        left_layout.addLayout(hdr)

        left_layout.addWidget(_divider())

        # Search bar
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍  Search product by name, brand, or barcode…")
        self.search_input.setFixedHeight(40)
        self.search_input.setStyleSheet(_INPUT_STYLE)
        self.search_input.textChanged.connect(self._on_search)
        left_layout.addWidget(self.search_input)

        # Product table
        self.product_table = QTableWidget()
        self.product_table.setColumnCount(5)
        self.product_table.setHorizontalHeaderLabels(["ID", "Name", "Brand", "Price", "Stock"])
        self.product_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.product_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.product_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.product_table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        self.product_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.product_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.product_table.doubleClicked.connect(self._add_selected_to_cart)
        self.product_table.setColumnHidden(0, True)
        self.product_table.setAlternatingRowColors(True)
        self.product_table.verticalHeader().setVisible(False)
        self.product_table.setShowGrid(True)
        self.product_table.setStyleSheet(_TABLE_STYLE)
        left_layout.addWidget(self.product_table)

        # Add to cart button
        add_btn = QPushButton("  Add to Cart")
        add_btn.setIcon(qta.icon('fa5s.cart-plus', color='white'))
        add_btn.setIconSize(QSize(16, 16))
        add_btn.setFixedHeight(42)
        add_btn.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        add_btn.setStyleSheet(f"""
            QPushButton {{
                background: {_ACCENT};
                color: white;
                border: none;
                border-radius: 10px;
                font-weight: bold;
            }}
            QPushButton:hover {{ background: #3CA0DC; }}
            QPushButton:pressed {{ background: #005A8A; }}
        """)
        add_btn.clicked.connect(self._add_selected_to_cart)
        left_layout.addWidget(add_btn)

        # ── RIGHT: cart + order panel ─────────────────────────────────────
        right_card = QFrame()
        right_card.setObjectName("card")
        right_card.setMinimumWidth(400)
        right_card.setMaximumWidth(480)
        right_card.setStyleSheet(_CARD_STYLE)
        right_layout = QVBoxLayout(right_card)
        right_layout.setContentsMargins(18, 16, 18, 16)
        right_layout.setSpacing(0)

        # ── Zone 1: Cart header ───────────────────────────────────────────
        cart_hdr = QHBoxLayout()
        cart_hdr.setContentsMargins(0, 0, 0, 8)
        cart_title = QLabel("🛒  Cart")
        cart_title.setFont(QFont("Segoe UI", 15, QFont.Weight.Bold))
        cart_title.setStyleSheet(f"color: {_ACCENT}; background: transparent; letter-spacing: 1px;")
        cart_hdr.addWidget(cart_title)
        cart_hdr.addStretch()
        self.lbl_items = QLabel("0 items")
        self.lbl_items.setStyleSheet(
            f"color: #FFFFFF; font-size: 11px; background: {_ACCENT}; "
            "border-radius: 10px; padding: 2px 10px; font-weight: bold;"
        )
        cart_hdr.addWidget(self.lbl_items)
        right_layout.addLayout(cart_hdr)

        # Cart table — stretches to fill available space
        self.cart_table = QTableWidget()
        self.cart_table.setColumnCount(4)
        self.cart_table.setHorizontalHeaderLabels(["Product", "Qty", "Price", "Subtotal"])
        self.cart_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.cart_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        self.cart_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.cart_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.cart_table.setColumnWidth(1, 44)
        self.cart_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.cart_table.verticalHeader().setVisible(False)
        self.cart_table.setAlternatingRowColors(True)
        self.cart_table.setStyleSheet(_TABLE_STYLE)
        self.cart_table.doubleClicked.connect(self._edit_cart_qty)
        right_layout.addWidget(self.cart_table, stretch=1)



        right_layout.addSpacing(10)
        right_layout.addWidget(_divider())
        right_layout.addSpacing(8)

        # ── Zone 2: Order details (compact) ──────────────────────────────

        # Customer + Payment side by side
        cp_row = QHBoxLayout()
        cp_row.setSpacing(10)

        cust_col = QVBoxLayout()
        cust_col.setSpacing(3)
        cust_lbl = QLabel("Customer Name")
        cust_col.addWidget(cust_lbl)
        self.cust_name_input = QLineEdit()
        self.cust_name_input.setPlaceholderText("Walk-in / type name…")
        self.cust_name_input.setFixedHeight(34)
        self.cust_name_input.setStyleSheet(_INPUT_STYLE)
        cust_col.addWidget(self.cust_name_input)
        cp_row.addLayout(cust_col)

        pay_col = QVBoxLayout()
        pay_col.setSpacing(3)
        pay_lbl = QLabel("Payment Method")
        pay_col.addWidget(pay_lbl)
        self.pay_method = QComboBox()
        self.pay_method.addItems(["Cash", "GCash", "Card", "Bank Transfer"])
        self.pay_method.setFixedHeight(34)
        self.pay_method.setStyleSheet(_INPUT_STYLE)
        pay_col.addWidget(self.pay_method)
        cp_row.addLayout(pay_col)

        right_layout.addLayout(cp_row)
        right_layout.addSpacing(8)

        # Discount + Amount Paid side by side
        da_row = QHBoxLayout()
        da_row.setSpacing(10)

        disc_col = QVBoxLayout()
        disc_col.setSpacing(3)
        disc_col.addWidget(QLabel("Discount"))
        self.discount_spin = QDoubleSpinBox()
        self.discount_spin.setRange(0, 999999)
        self.discount_spin.setPrefix("₱ ")
        self.discount_spin.setFixedHeight(34)
        self.discount_spin.setStyleSheet(_INPUT_STYLE)
        self.discount_spin.valueChanged.connect(self._update_totals)
        disc_col.addWidget(self.discount_spin)
        da_row.addLayout(disc_col)

        paid_col = QVBoxLayout()
        paid_col.setSpacing(3)
        paid_col.addWidget(QLabel("Amount Paid"))
        self.paid_spin = QDoubleSpinBox()
        self.paid_spin.setRange(0, 9999999)
        self.paid_spin.setPrefix("₱ ")
        self.paid_spin.setFixedHeight(34)
        self.paid_spin.setStyleSheet(_INPUT_STYLE)
        self.paid_spin.valueChanged.connect(self._update_totals)
        paid_col.addWidget(self.paid_spin)
        da_row.addLayout(paid_col)

        right_layout.addLayout(da_row)
        right_layout.addSpacing(10)

        # ── Zone 3: Totals summary box ────────────────────────────────────
        totals_frame = QFrame()
        totals_frame.setObjectName("totals")
        totals_frame.setStyleSheet(f"""
            QFrame#totals {{
                background: #EFF6FF;
                border-radius: 10px;
                border: 1.5px solid #BFDBFE;
            }}
        """)
        totals_vbox = QVBoxLayout(totals_frame)
        totals_vbox.setContentsMargins(14, 10, 14, 10)
        totals_vbox.setSpacing(5)

        for attr, label_text, style in [
            ("lbl_subtotal", "Subtotal",  f"color: {_TEXT_MUTE}; font-size: 12px; background: transparent;"),
            ("lbl_discount", "Discount",  f"color: {_TEXT_MUTE}; font-size: 11px; background: transparent;"),
            ("lbl_total",    "TOTAL",     f"color: {_GREEN}; font-size: 16px; font-weight: bold; background: transparent;"),
            ("lbl_change",   "Change",    f"color: {_ACCENT}; font-size: 12px; background: transparent;"),
        ]:
            row = QHBoxLayout()
            row.setContentsMargins(0, 0, 0, 0)
            key_lbl = QLabel(label_text)
            key_lbl.setStyleSheet(style)
            val_lbl = QLabel("₱0.00")
            val_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
            val_lbl.setStyleSheet(style)
            row.addWidget(key_lbl)
            row.addStretch()
            row.addWidget(val_lbl)
            totals_vbox.addLayout(row)
            setattr(self, attr + "_key", key_lbl)
            setattr(self, attr, val_lbl)

        right_layout.addWidget(totals_frame)
        right_layout.addSpacing(10)

        # ── Zone 4: Action buttons ────────────────────────────────────────
        process_btn = QPushButton("  Complete Sale")
        process_btn.setIcon(qta.icon('fa5s.check-circle', color='white'))
        process_btn.setIconSize(QSize(16, 16))
        process_btn.setFixedHeight(48)
        process_btn.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        process_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #16A34A, stop:1 #22C55E);
                color: white;
                border: none;
                border-radius: 12px;
                font-weight: bold;
                letter-spacing: 0.5px;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #22C55E, stop:1 #4ADE80);
            }}
            QPushButton:pressed {{ background: #15803D; }}
            QPushButton:disabled {{ background: #DCFCE7; color: #86EFAC; }}
        """)
        process_btn.clicked.connect(self._process_transaction)
        right_layout.addWidget(process_btn)

        right_layout.addSpacing(6)

        clear_btn = QPushButton("  New Transaction")
        clear_btn.setIcon(qta.icon('fa5s.redo', color='#1565C0'))
        clear_btn.setIconSize(QSize(13, 13))
        clear_btn.setFixedHeight(36)
        clear_btn.setStyleSheet(f"""
            QPushButton {{
                background: #EFF6FF;
                color: {_ACCENT};
                border: 1.5px solid #BFDBFE;
                border-radius: 10px;
                font-size: 11px;
                font-weight: bold;
            }}
            QPushButton:hover {{ background: #DBEAFE; }}
        """)
        clear_btn.clicked.connect(self._clear_cart)
        right_layout.addWidget(clear_btn)

        # ── Assemble ──────────────────────────────────────────────────────
        root.addWidget(left_card, stretch=3)
        root.addWidget(right_card, stretch=2)

        # Style QLabel form labels
        for lbl in right_card.findChildren(QLabel):
            if lbl.text() in ("Customer Name", "Payment Method", "Discount", "Amount Paid"):
                lbl.setStyleSheet(f"color: {_TEXT_MUTE}; font-size: 10px; font-weight: bold; "
                                  "letter-spacing: 0.5px; background: transparent;")

        self._load_products(get_all_products())

    def _barcode_quick_add(self):
        barcode = self.barcode_input.text().strip()
        if not barcode:
            return
        self.barcode_input.clear()
        results = search_products(barcode)
        product = next((p for p in results if p.barcode == barcode), None)
        if product is None and results:
            product = results[0]
        if not product:
            QMessageBox.warning(self, "Not Found", f"No product found for: {barcode}")
            return
        for item in self.cart:
            if item["product_id"] == product.id:
                ok, msg = validate_cart_item(product.id, item["quantity"] + 1)
                if not ok:
                    QMessageBox.warning(self, "Stock", msg)
                    return
                item["quantity"] += 1
                self._refresh_cart()
                return
        ok, msg = validate_cart_item(product.id, 1)
        if not ok:
            QMessageBox.warning(self, "Stock", msg)
            return
        self.cart.append({
            "product_id": product.id,
            "product_name": product.name,
            "quantity": 1,
            "unit_price": product.price,
        })
        self._refresh_cart()

    # ── Helpers ───────────────────────────────────────────────────────────
    def refresh(self):
        """Called by MainWindow when navigating to POS — reloads products."""
        self._load_products(get_all_products())

    def _load_products(self, products):
        self.product_table.setRowCount(len(products))
        for row, p in enumerate(products):
            self.product_table.setItem(row, 0, QTableWidgetItem(str(p.id)))
            name_item = QTableWidgetItem(p.name)
            self.product_table.setItem(row, 1, name_item)
            brand_item = QTableWidgetItem(p.brand or "")
            brand_item.setForeground(QColor(_TEXT_MUTE))
            self.product_table.setItem(row, 2, brand_item)
            price_item = QTableWidgetItem(f"₱{p.price:,.2f}")
            price_item.setForeground(QColor(_ACCENT))
            self.product_table.setItem(row, 3, price_item)
            stock_item = QTableWidgetItem(str(p.stock_quantity))
            if p.stock_quantity <= p.reorder_level:
                stock_item.setForeground(QColor(_RED))
            else:
                stock_item.setForeground(QColor(_GREEN))
            self.product_table.setItem(row, 4, stock_item)

    def _on_search(self, text):
        if text.strip():
            self._load_products(search_products(text.strip()))
        else:
            self._load_products(get_all_products())

    def _add_selected_to_cart(self):
        row = self.product_table.currentRow()
        if row < 0:
            return
        product_id = int(self.product_table.item(row, 0).text())
        name = self.product_table.item(row, 1).text()
        price_text = self.product_table.item(row, 3).text().replace("₱", "").replace(",", "")
        price = float(price_text)
        stock_text = self.product_table.item(row, 4).text()
        stock = int(stock_text)

        # Check if already in cart
        for item in self.cart:
            if item["product_id"] == product_id:
                ok, msg = validate_cart_item(product_id, item["quantity"] + 1)
                if not ok:
                    QMessageBox.warning(self, "Stock", msg)
                    return
                item["quantity"] += 1
                self._refresh_cart()
                return

        ok, msg = validate_cart_item(product_id, 1)
        if not ok:
            QMessageBox.warning(self, "Stock", msg)
            return

        self.cart.append({
            "product_id": product_id,
            "product_name": name,
            "quantity": 1,
            "unit_price": price
        })
        self._refresh_cart()

    def _refresh_cart(self):
        self.cart_table.setRowCount(len(self.cart))
        for row, item in enumerate(self.cart):
            subtotal = item["quantity"] * item["unit_price"]
            name_item = QTableWidgetItem(item["product_name"])
            self.cart_table.setItem(row, 0, name_item)
            qty_item = QTableWidgetItem(str(item["quantity"]))
            qty_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.cart_table.setItem(row, 1, qty_item)
            self.cart_table.setItem(row, 2, QTableWidgetItem(f"₱{item['unit_price']:,.2f}"))
            self.cart_table.setItem(row, 3, QTableWidgetItem(f"₱{subtotal:,.2f}"))
        self.lbl_items.setText(f"{len(self.cart)} item{'s' if len(self.cart) != 1 else ''}")
        self._update_totals()

    def _edit_cart_qty(self, index):
        """Double-click on any cart row to change its quantity."""
        row = index.row()
        if row < 0 or row >= len(self.cart):
            return
        from PyQt6.QtWidgets import QInputDialog
        item = self.cart[row]
        # Determine available stock for this product from the product table
        stock = 9999
        for r in range(self.product_table.rowCount()):
            if self.product_table.item(r, 0) and \
               int(self.product_table.item(r, 0).text()) == item["product_id"]:
                stock = int(self.product_table.item(r, 4).text())
                break
        new_qty, ok = QInputDialog.getInt(
            self, "Update Quantity",
            f"Quantity for {item['product_name']}:",
            item["quantity"], 1, stock, 1
        )
        if ok:
            item["quantity"] = new_qty
            self._refresh_cart()

    def _remove_from_cart(self):
        row = self.cart_table.currentRow()
        if row >= 0:
            self.cart.pop(row)
            self._refresh_cart()

    def _clear_cart(self):
        self.cart.clear()
        self.discount_spin.setValue(0)
        self.paid_spin.setValue(0)
        self.cust_name_input.clear()
        self._refresh_cart()

    def _update_totals(self):
        subtotal = sum(i["quantity"] * i["unit_price"] for i in self.cart)
        discount = self.discount_spin.value()
        total = max(subtotal - discount, 0)
        paid = self.paid_spin.value()
        change = paid - total

        self.lbl_subtotal.setText(f"₱{subtotal:,.2f}")
        self.lbl_discount.setText(f"₱{discount:,.2f}")
        self.lbl_total.setText(f"₱{total:,.2f}")
        self.lbl_change.setText(f"₱{change:,.2f}")
        if change < 0:
            self.lbl_change.setStyleSheet(f"color: {_RED}; font-size: 12px; background: transparent;")
            self.lbl_change_key.setStyleSheet(f"color: {_RED}; font-size: 12px; background: transparent;")
        else:
            self.lbl_change.setStyleSheet(f"color: {_ACCENT}; font-size: 12px; background: transparent;")
            self.lbl_change_key.setStyleSheet(f"color: {_ACCENT}; font-size: 12px; background: transparent;")

    def _process_transaction(self):
        if not self.cart:
            QMessageBox.warning(self, "Empty Cart", "Please add items to the cart first.")
            return
        subtotal = sum(i["quantity"] * i["unit_price"] for i in self.cart)
        discount = self.discount_spin.value()
        total = max(subtotal - discount, 0)
        paid = self.paid_spin.value()
        if paid < total:
            QMessageBox.warning(self, "Insufficient Payment",
                                f"Amount paid (₱{paid:,.2f}) is less than total (₱{total:,.2f}).")
            return

        customer_name = self.cust_name_input.text().strip()
        payment_method = self.pay_method.currentText()

        try:
            txn = process_transaction(
                cart_items=self.cart,
                customer_id=None,
                cashier_id=self.user.id,
                discount=discount,
                payment_method=payment_method,
                amount_paid=paid,
                customer_name=customer_name
            )
            # Show post-sale action dialog
            dlg = SaleCompleteDialog(txn, self.cart, discount, paid, self,
                                     cashier_name=self.user.full_name)
            dlg.exec()
            self._clear_cart()
            self._load_products(get_all_products())
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Transaction failed:\n{e}")
