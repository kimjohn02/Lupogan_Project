from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QComboBox,
    QHeaderView, QMessageBox, QDialog, QFormLayout,
    QDoubleSpinBox, QTextEdit, QDialogButtonBox,
    QAbstractItemView, QDateTimeEdit, QFrame, QSplitter, QFileDialog
)
from PyQt6.QtCore import Qt, QDateTime, QSize
from PyQt6.QtGui import QFont, QColor
import qtawesome as qta
from controllers.service_controller import (
    get_all_service_jobs, get_service_jobs_by_status, get_service_job_by_id,
    create_service_job, update_service_job, delete_service_job
)
from controllers.customer_controller import get_all_customers

STATUS_COLORS = {
    "Pending": "#D97706",
    "In Progress": "#1565C0",
    "Completed": "#16A34A",
    "Released": "#0891B2",
    "Cancelled": "#DC2626",
}
STATUSES = list(STATUS_COLORS.keys())


class ServiceJobDialog(QDialog):
    def __init__(self, job=None, parent=None):
        super().__init__(parent)
        self.job = job
        self.setWindowTitle("Edit Service Job" if job else "New Service Job")
        self.setMinimumWidth(460)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        form = QFormLayout()
        form.setSpacing(10)

        # Customer
        self.customer_combo = QComboBox()
        self.customer_combo.setEditable(True)
        self.customer_combo.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.customer_combo.lineEdit().setPlaceholderText("Search or type new name...")
        self.customer_combo.addItem("Walk-in / Unknown", None)
        for c in get_all_customers():
            self.customer_combo.addItem(f"{c.name} ({c.phone})" if c.phone else c.name, c.id)

        self.technician = QLineEdit()
        self.technician.setFixedHeight(36)
        self.device = QLineEdit()
        self.device.setFixedHeight(36)
        self.issue = QTextEdit()
        self.issue.setFixedHeight(80)
        self.diagnosis = QTextEdit()
        self.diagnosis.setFixedHeight(60)
        self.cost = QDoubleSpinBox()
        self.cost.setRange(0, 999999)
        self.cost.setPrefix("₱ ")
        self.cost.setFixedHeight(36)
        self.status_combo = QComboBox()
        self.status_combo.addItems(STATUSES)
        self.parts_used = QTextEdit()
        self.parts_used.setFixedHeight(60)
        self.parts_used.setPlaceholderText("e.g. 1x Thermal Paste, 1x 8GB DDR4 RAM")
        self.notes = QTextEdit()
        self.notes.setFixedHeight(60)

        form.addRow("Customer:", self.customer_combo)
        form.addRow("Technician:", self.technician)
        form.addRow("Device *:", self.device)
        form.addRow("Issue *:", self.issue)
        form.addRow("Diagnosis:", self.diagnosis)
        form.addRow("Service Cost:", self.cost)
        form.addRow("Status:", self.status_combo)
        form.addRow("Parts Used:", self.parts_used)
        form.addRow("Notes:", self.notes)
        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._validate)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        if self.job:
            if self.job.customer_id:
                idx = self.customer_combo.findData(self.job.customer_id)
                if idx >= 0:
                    self.customer_combo.setCurrentIndex(idx)
            self.technician.setText(self.job.technician or "")
            self.device.setText(self.job.device_description or "")
            self.issue.setPlainText(self.job.issue or "")
            self.diagnosis.setPlainText(self.job.diagnosis or "")
            self.cost.setValue(self.job.cost or 0)
            idx = self.status_combo.findText(self.job.status)
            if idx >= 0:
                self.status_combo.setCurrentIndex(idx)
            self.parts_used.setPlainText(self.job.parts_used or "")
            self.notes.setPlainText(self.job.notes or "")

    def _validate(self):
        if not self.device.text().strip():
            QMessageBox.warning(self, "Required", "Device description is required.")
            return
        if not self.issue.toPlainText().strip():
            QMessageBox.warning(self, "Required", "Issue description is required.")
            return
        self.accept()

    def get_data(self):
        text = self.customer_combo.currentText().strip()
        idx = self.customer_combo.findText(text)
        
        if idx >= 0:
            # Customer selected from list
            cust_id = self.customer_combo.itemData(idx)
        elif text and text != "Walk-in / Unknown":
            # New custom name typed; auto-create customer
            from controllers.customer_controller import add_customer
            new_c = add_customer(name=text)
            cust_id = new_c.id
        else:
            cust_id = None
            
        return {
            "customer_id": cust_id,
            "technician": self.technician.text().strip() or None,
            "device_description": self.device.text().strip(),
            "issue": self.issue.toPlainText().strip(),
            "diagnosis": self.diagnosis.toPlainText().strip() or None,
            "cost": self.cost.value(),
            "status": self.status_combo.currentText(),
            "parts_used": self.parts_used.toPlainText().strip() or None,
            "notes": self.notes.toPlainText().strip() or None,
        }


class ServiceJobSlipDialog(QDialog):
    """Printable release slip for a completed/released service job."""

    def __init__(self, job, customer_name, parent=None):
        super().__init__(parent)
        self.job = job
        self.setWindowTitle(f"Job Release Slip — #{job.id:04d}")
        self.setFixedSize(480, 600)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 16)
        layout.setSpacing(10)

        title = QLabel("TechServe")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setStyleSheet("color: #1565C0; letter-spacing: 2px;")
        subtitle = QLabel("Service Job Release Slip")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("color: #64748B; font-size: 12px;")
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("color: #CBD5E1;")

        self.info = QTextEdit()
        self.info.setReadOnly(True)
        self.info.setFont(QFont("Courier New", 10))
        self.info.setStyleSheet(
            "background: #F8FAFC; border: 1px solid #CBD5E1; "
            "border-radius: 8px; color: #1A2B4A; padding: 6px;")

        from datetime import datetime
        date_in  = job.date_in.strftime("%m/%d/%Y")  if job.date_in  else "—"
        date_out = job.date_out.strftime("%m/%d/%Y") if job.date_out else datetime.now().strftime("%m/%d/%Y")
        W = 44
        lines = [
            f"  {'Job #':<14}: #{job.id:04d}",
            f"  {'Date In':<14}: {date_in}",
            f"  {'Date Out':<14}: {date_out}",
            f"  {'Status':<14}: {job.status}",
            "-" * W,
            f"  {'Customer':<14}: {customer_name}",
            f"  {'Device':<14}: {(job.device_description or '—')[:28]}",
            f"  {'Technician':<14}: {(job.technician or '—')[:28]}",
            "-" * W,
            "  ISSUE:",
            f"  {(job.issue or '—')[:60]}",
            "",
            "  DIAGNOSIS:",
            f"  {(job.diagnosis or '—')[:60]}",
            "",
            "  PARTS USED:",
            f"  {(job.parts_used or '—')[:60]}",
            "-" * W,
            f"  SERVICE COST: ₱{job.cost:>10,.2f}",
            "-" * W,
            "",
            "  Notes:",
            f"  {(job.notes or '—')[:60]}",
            "",
            "  Customer Signature: ___________________",
            "",
            "  Thank you for choosing TechServe!",
        ]
        self.info.setPlainText("\n".join(lines))

        btn_row = QHBoxLayout()
        pdf_btn = QPushButton("  Save as PDF")
        pdf_btn.setObjectName("warningBtn")
        pdf_btn.setFixedHeight(38)
        pdf_btn.clicked.connect(self._save_pdf)
        close_btn = QPushButton("Close")
        close_btn.setFixedHeight(38)
        close_btn.clicked.connect(self.accept)
        btn_row.addWidget(pdf_btn)
        btn_row.addWidget(close_btn)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(sep)
        layout.addWidget(self.info)
        layout.addLayout(btn_row)

    def _save_pdf(self):
        default = f"job_slip_{self.job.id:04d}.pdf"
        path, _ = QFileDialog.getSaveFileName(
            self, "Save Release Slip as PDF", default, "PDF Files (*.pdf)")
        if not path:
            return
        try:
            from PyQt6.QtPrintSupport import QPrinter
            from PyQt6.QtGui import QTextDocument, QPageLayout
            from PyQt6.QtCore import QMarginsF
            printer = QPrinter(QPrinter.PrinterMode.HighResolution)
            printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
            printer.setOutputFileName(path)
            printer.setPageMargins(QMarginsF(15, 15, 15, 15), QPageLayout.Unit.Millimeter)
            doc = QTextDocument()
            doc.setDefaultFont(QFont("Courier New", 10))
            import html
            escaped = html.escape(self.info.toPlainText())
            doc.setHtml(
                "<html><body style='font-family:Courier New; font-size:10pt; "
                "white-space:pre; color:#000000;'>"
                f"<pre>{escaped}</pre></body></html>"
            )
            doc.print_(printer)
            QMessageBox.information(self, "Saved", f"Slip saved to:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not save PDF:\n{e}")


class ServicesPage(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self._build_ui()
        self.load_jobs()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)

        # Header
        header = QHBoxLayout()
        lbl = QLabel("Services & Repairs")
        lbl.setObjectName("sectionTitle")
        lbl.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        header.addWidget(lbl)
        header.addStretch()

        self.filter_combo = QComboBox()
        self.filter_combo.addItem("All Statuses", "all")
        for s in STATUSES:
            self.filter_combo.addItem(s, s)
        self.filter_combo.currentIndexChanged.connect(self.load_jobs)
        self.filter_combo.setFixedHeight(36)
        header.addWidget(self.filter_combo)

        new_btn = QPushButton("  New Job")
        new_btn.setIcon(qta.icon('fa5s.plus', color='white'))
        new_btn.setIconSize(QSize(13, 13))
        new_btn.setFixedHeight(36)
        new_btn.setObjectName("successBtn")
        new_btn.clicked.connect(self._new_job)
        header.addWidget(new_btn)
        layout.addLayout(header)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels(
            ["ID", "Customer", "Device", "Issue", "Technician", "Status", "Cost", "Parts Used", "Date In"]
        )
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(7, QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setColumnHidden(0, True)
        self.table.doubleClicked.connect(self._edit_job)
        layout.addWidget(self.table)

        btn_row = QHBoxLayout()
        edit_btn = QPushButton("  Edit / Update")
        edit_btn.setIcon(qta.icon('fa5s.edit', color='white'))
        edit_btn.setIconSize(QSize(13, 13))
        edit_btn.setFixedHeight(36)
        edit_btn.clicked.connect(self._edit_job)
        del_btn = QPushButton("  Delete")
        del_btn.setIcon(qta.icon('fa5s.trash-alt', color='white'))
        del_btn.setIconSize(QSize(13, 13))
        del_btn.setObjectName("dangerBtn")
        del_btn.setFixedHeight(36)
        del_btn.clicked.connect(self._delete_job)
        btn_row.addWidget(edit_btn)
        btn_row.addWidget(del_btn)
        btn_row.addStretch()
        layout.addLayout(btn_row)

    def refresh(self):
        self.load_jobs()

    def load_jobs(self):
        customers = {c.id: c.name for c in get_all_customers()}
        status_filter = self.filter_combo.currentData()
        jobs = get_service_jobs_by_status(status_filter)

        self.table.setRowCount(len(jobs))
        for row, j in enumerate(jobs):
            self.table.setItem(row, 0, QTableWidgetItem(str(j.id)))
            cust = customers.get(j.customer_id, "Walk-in") if j.customer_id else "Walk-in"
            self.table.setItem(row, 1, QTableWidgetItem(cust))
            self.table.setItem(row, 2, QTableWidgetItem(j.device_description or ""))
            self.table.setItem(row, 3, QTableWidgetItem((j.issue or "")[:50]))
            self.table.setItem(row, 4, QTableWidgetItem(j.technician or "—"))
            status_item = QTableWidgetItem(j.status)
            color = STATUS_COLORS.get(j.status, "#ECEFF4")
            status_item.setForeground(QColor(color))
            self.table.setItem(row, 5, status_item)
            self.table.setItem(row, 6, QTableWidgetItem(f"₱{j.cost:,.2f}"))
            parts_str = (j.parts_used or "")[:40]
            self.table.setItem(row, 7, QTableWidgetItem(parts_str))
            date_str = j.date_in.strftime("%m/%d/%Y") if j.date_in else ""
            self.table.setItem(row, 8, QTableWidgetItem(date_str))

    def _new_job(self):
        dlg = ServiceJobDialog(parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            data = dlg.get_data()
            try:
                create_service_job(
                    customer_id=data["customer_id"],
                    technician=data["technician"],
                    device_description=data["device_description"],
                    issue=data["issue"],
                    diagnosis=data.get("diagnosis"),
                    cost=data.get("cost", 0.0),
                    status=data.get("status", "Pending"),
                    notes=data.get("notes") or "",
                    parts_used=data.get("parts_used") or ""
                )
                self.load_jobs()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def _edit_job(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, "Select", "Please select a job to edit.")
            return
        job_id = int(self.table.item(row, 0).text())
        job = get_service_job_by_id(job_id)
        if not job:
            return
        old_status = job.status
        dlg = ServiceJobDialog(job=job, parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            try:
                data = dlg.get_data()
                update_service_job(job_id, data)
                self.load_jobs()
                new_status = data["status"]
                if new_status in ("Released", "Completed") and old_status != new_status:
                    updated_job = get_service_job_by_id(job_id)
                    if updated_job:
                        customers = {c.id: c.name for c in get_all_customers()}
                        cust_name = customers.get(updated_job.customer_id, "Walk-in") \
                            if updated_job.customer_id else "Walk-in"
                        reply = QMessageBox.question(
                            self, "Print Slip",
                            f"Job status changed to '{new_status}'.\nSave a release slip PDF?",
                            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                        )
                        if reply == QMessageBox.StandardButton.Yes:
                            ServiceJobSlipDialog(updated_job, cust_name, parent=self).exec()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def _delete_job(self):
        row = self.table.currentRow()
        if row < 0:
            return
        job_id = int(self.table.item(row, 0).text())
        reply = QMessageBox.question(
            self, "Confirm", "Delete this service job?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            delete_service_job(job_id)
            self.load_jobs()
