from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QDateEdit,
    QFrame, QComboBox, QMessageBox
)
from PyQt6.QtCore import Qt, QDate, QSize
from PyQt6.QtGui import QFont
import qtawesome as qta
from controllers.pos_controller import get_transactions_by_range, get_sales_report, get_best_selling_report
from controllers.inventory_controller import get_low_stock_products
from controllers.service_controller import get_service_jobs_by_date_range
from datetime import date


class ReportsPage(QWidget):
    def __init__(self):
        super().__init__()
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        lbl = QLabel("Reports")
        lbl.setObjectName("sectionTitle")
        lbl.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        layout.addWidget(lbl)

        # Date filter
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

        self.report_type = QComboBox()
        self.report_type.addItems(["Sales Summary", "Best Selling Products",
                                    "Low Stock", "Service Jobs Report"])
        self.report_type.setFixedHeight(36)
        filter_row.addWidget(self.report_type)

        gen_btn = QPushButton("  Generate Report")
        gen_btn.setIcon(qta.icon('fa5s.chart-line', color='white'))
        gen_btn.setIconSize(QSize(13, 13))
        gen_btn.setFixedHeight(36)
        gen_btn.clicked.connect(self._generate)
        filter_row.addWidget(gen_btn)

        export_btn = QPushButton("  Export CSV")
        export_btn.setIcon(qta.icon('fa5s.file-download', color='white'))
        export_btn.setIconSize(QSize(13, 13))
        export_btn.setFixedHeight(36)
        export_btn.setObjectName("warningBtn")
        export_btn.clicked.connect(self._export_csv)
        filter_row.addWidget(export_btn)

        filter_row.addStretch()
        layout.addLayout(filter_row)

        # Summary cards
        self.summary_row = QHBoxLayout()
        self.summary_row.setSpacing(16)
        layout.addLayout(self.summary_row)

        # Table
        self.table = QTableWidget()
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table)

        self._generate()

    def _generate(self):
        report = self.report_type.currentText()
        start = self.date_from.date().toPyDate()
        end = self.date_to.date().toPyDate()

        # Clear summary
        for i in reversed(range(self.summary_row.count())):
            w = self.summary_row.itemAt(i).widget()
            if w:
                w.setParent(None)

        if report == "Sales Summary":
            self._report_sales(start, end)
        elif report == "Best Selling Products":
            self._report_best_selling(start, end)
        elif report == "Low Stock":
            self._report_low_stock()
        elif report == "Service Jobs Report":
            self._report_service_jobs(start, end)

    def _add_summary_card(self, title, value, color="#8CC8F0"):
        card = QFrame()
        card.setObjectName("card")
        v = QVBoxLayout(card)
        v.setContentsMargins(16, 12, 16, 12)
        val_lbl = QLabel(value)
        val_lbl.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        val_lbl.setStyleSheet(f"color: {color};")
        title_lbl = QLabel(title)
        title_lbl.setStyleSheet("color: #7AACC8; font-size: 11px;")
        v.addWidget(val_lbl)
        v.addWidget(title_lbl)
        self.summary_row.addWidget(card)

    def _report_sales(self, start, end):
        from controllers.customer_controller import get_all_customers
        customers = {c.id: c.name for c in get_all_customers()}
        data = get_sales_report(start, end)
        txns = data["transactions"]

        self._add_summary_card("Total Sales", f"₱{data['total_sales']:,.2f}", "#37B24D")
        self._add_summary_card("Transactions", str(data["count"]), "#8CC8F0")
        self._add_summary_card("Total Discounts", f"₱{data['total_discounts']:,.2f}", "#FAB005")

        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(
            ["Txn #", "Date", "Customer", "Subtotal", "Discount", "Total"]
        )
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.table.setRowCount(len(txns))
        for row, t in enumerate(txns):
            self.table.setItem(row, 0, QTableWidgetItem(f"#{t.id:06d}"))
            self.table.setItem(row, 1, QTableWidgetItem(t.date.strftime("%m/%d/%Y %I:%M %p")))
            cust_name = customers.get(t.customer_id, "Walk-in") if t.customer_id else "Walk-in"
            self.table.setItem(row, 2, QTableWidgetItem(cust_name))
            self.table.setItem(row, 3, QTableWidgetItem(f"₱{t.subtotal:,.2f}"))
            self.table.setItem(row, 4, QTableWidgetItem(f"₱{t.discount:,.2f}"))
            self.table.setItem(row, 5, QTableWidgetItem(f"₱{t.total_amount:,.2f}"))

    def _report_best_selling(self, start, end):
        rows = get_best_selling_report(start, end)
        self._add_summary_card("Unique Products Sold", str(len(rows)), "#8CC8F0")

        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Product", "Qty Sold", "Revenue"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.setRowCount(len(rows))
        for row, (name, qty, revenue) in enumerate(rows):
            self.table.setItem(row, 0, QTableWidgetItem(name))
            self.table.setItem(row, 1, QTableWidgetItem(str(qty)))
            self.table.setItem(row, 2, QTableWidgetItem(f"₱{revenue:,.2f}"))

    def _report_low_stock(self):
        products = get_low_stock_products()
        self._add_summary_card("Low Stock Items", str(len(products)), "#FF6B6B")

        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(
            ["Name", "Category", "Brand", "Stock", "Reorder Level"]
        )
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.setRowCount(len(products))
        for row, p in enumerate(products):
            self.table.setItem(row, 0, QTableWidgetItem(p.name))
            self.table.setItem(row, 1, QTableWidgetItem(p.category))
            self.table.setItem(row, 2, QTableWidgetItem(p.brand or ""))
            from PyQt6.QtGui import QColor
            stock_item = QTableWidgetItem(str(p.stock_quantity))
            stock_item.setForeground(QColor("#FF6B6B"))
            self.table.setItem(row, 3, stock_item)
            self.table.setItem(row, 4, QTableWidgetItem(str(p.reorder_level)))

    def _report_service_jobs(self, start, end):
        jobs = get_service_jobs_by_date_range(start, end)
        completed = sum(1 for j in jobs if j.status == "Completed")
        total_revenue = sum(j.cost for j in jobs)

        self._add_summary_card("Total Jobs", str(len(jobs)), "#8CC8F0")
        self._add_summary_card("Completed", str(completed), "#37B24D")
        self._add_summary_card("Service Revenue", f"₱{total_revenue:,.2f}", "#3CA0DC")

        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(
            ["Job #", "Device", "Technician", "Status", "Cost", "Date In"]
        )
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.setRowCount(len(jobs))
        for row, j in enumerate(jobs):
            self.table.setItem(row, 0, QTableWidgetItem(f"#{j.id:04d}"))
            self.table.setItem(row, 1, QTableWidgetItem(j.device_description or ""))
            self.table.setItem(row, 2, QTableWidgetItem(j.technician or "—"))
            self.table.setItem(row, 3, QTableWidgetItem(j.status))
            self.table.setItem(row, 4, QTableWidgetItem(f"₱{j.cost:,.2f}"))
            date_str = j.date_in.strftime("%m/%d/%Y") if j.date_in else ""
            self.table.setItem(row, 5, QTableWidgetItem(date_str))

    def _export_csv(self):
        import csv
        import os
        from PyQt6.QtWidgets import QFileDialog
        if self.table.rowCount() == 0:
            QMessageBox.information(self, "No Data", "Generate a report first before exporting.")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Save CSV", f"report_{date.today()}.csv", "CSV Files (*.csv)")
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                headers = [self.table.horizontalHeaderItem(c).text()
                           for c in range(self.table.columnCount())]
                writer.writerow(headers)
                for row in range(self.table.rowCount()):
                    writer.writerow([
                        self.table.item(row, col).text() if self.table.item(row, col) else ""
                        for col in range(self.table.columnCount())
                    ])
            QMessageBox.information(self, "Exported", f"Report saved to:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
