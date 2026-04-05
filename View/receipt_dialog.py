import os
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QTextBrowser,
    QFileDialog, QMessageBox
)
from PyQt6.QtCore import Qt, QSize, QSizeF
from PyQt6.QtGui import QFont, QColor, QPageSize
from PyQt6.QtPrintSupport import QPrinter, QPrintDialog
from PyQt6.QtGui import QPageLayout
from datetime import datetime
import qtawesome as qta

_ASSETS = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "icons"
)


def _build_pdf_html(txn, cart_items, discount, amount_paid, cashier_name="") -> str:
    """Returns an HTML receipt optimised for 80 mm thermal PDF output."""
    txn_date = txn.date
    if isinstance(txn_date, datetime):
        date_str = txn_date.strftime("%b %d, %Y")
        time_str = txn_date.strftime("%I:%M %p")
    else:
        now = datetime.now()
        date_str = now.strftime("%b %d, %Y")
        time_str = now.strftime("%I:%M %p")

    total      = txn.total_amount
    change     = txn.change
    vat_sales  = total / 1.12
    vat_amount = total - vat_sales

    DASH = "-" * 48

    # Build item rows — left-align qty+name, right-align amount
    item_rows = ""
    for item in cart_items:
        sub  = item["quantity"] * item["unit_price"]
        qty  = str(item["quantity"])
        name = item["product_name"]
        amt  = f"&#8369;{sub:,.2f}"
        item_rows += f"""
        <tr>
          <td style="width:8%; padding:2px 0;">{qty}</td>
          <td style="padding:2px 6px;">{name}</td>
          <td style="width:30%; text-align:right; padding:2px 0; font-weight:bold;">{amt}</td>
        </tr>"""

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"/>
<style>
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  body {{
    font-family: 'Courier New', Courier, monospace;
    font-size: 9pt;
    color: #000000;
    background: #ffffff;
    padding: 6mm 5mm;
  }}
  .center  {{ text-align: center; }}
  .bold    {{ font-weight: bold; }}
  .dash    {{ color: #333; }}
  .italic  {{ font-style: italic; }}
  .small   {{ font-size: 8pt; color: #333; }}
  table    {{ width: 100%; border-collapse: collapse; }}
  td       {{ vertical-align: top; padding: 1px 0; }}
  .rr      {{ text-align: right; font-weight: bold; }}
</style></head>
<body>

  <!-- SHOP HEADER -->
  <div class="center bold" style="font-size:11pt;">TechServe</div>
  <div class="center small">Computer Parts &amp; Services</div>
  <div class="center small">Davao City</div>

  <br/>
  <div class="dash">{DASH}</div>
  <div class="center bold">SALES RECEIPT</div>
  <div class="dash">{DASH}</div>

  <!-- TRANSACTION INFO -->
  <table>
    <tr><td class="bold">Transaction #:</td><td class="rr">{txn.id}</td></tr>
    <tr><td class="bold">Date:</td>         <td class="rr">{date_str}</td></tr>
    <tr><td class="bold">Time:</td>         <td class="rr">{time_str}</td></tr>
    <tr><td class="bold">Cashier:</td>      <td class="rr">{cashier_name}</td></tr>
  </table>
  <div class="dash">{DASH}</div>

  <!-- ITEMS -->
  <table>
    <thead>
      <tr>
        <th style="text-align:left; width:8%;">QTY</th>
        <th style="text-align:left;">ITEM</th>
        <th style="text-align:right; width:30%;">TOTAL</th>
      </tr>
    </thead>
    <tbody>{item_rows}</tbody>
  </table>
  <div class="dash">{DASH}</div>

  <!-- VAT / AMOUNTS -->
  <table>
    <tr><td>AMOUNT DUE:</td> <td class="rr">&#8369;{total:,.2f}</td></tr>
    <tr><td>VAT SALES:</td>  <td class="rr">&#8369;{vat_sales:,.2f}</td></tr>
    <tr><td>VAT 12%:</td>    <td class="rr">&#8369;{vat_amount:,.2f}</td></tr>
  </table>
  <div class="dash">{DASH}</div>

  <table>
    <tr>
      <td class="bold" style="font-size:10pt;">GRAND TOTAL</td>
      <td class="rr"  style="font-size:10pt;">&#8369;{total:,.2f}</td>
    </tr>
  </table>

  <br/>
  <div class="bold">PAYMENT INFO</div>
  <div class="dash">{DASH}</div>
  <table>
    <tr><td class="bold">Method:</td>           <td class="rr">{txn.payment_method}</td></tr>
    <tr><td class="bold">Amount Tendered:</td>  <td class="rr">&#8369;{amount_paid:,.2f}</td></tr>
    <tr><td class="bold">Change Given:</td>     <td class="rr">&#8369;{change:,.2f}</td></tr>
  </table>
  <div class="dash">{DASH}</div>

  <br/>
  <div class="center">Thank You For Shopping With Us!</div>
  <div class="center">Please Come Again.</div>
  <br/>
  <div class="center italic small">Keep this invoice for return/refund.</div>
  <div class="center italic small">Return/refund within 7 days from purchase date.</div>

</body></html>"""


def _build_receipt_html(txn, cart_items, discount, amount_paid, cashier_name="") -> str:
    """Returns a thermal-style plain HTML receipt string."""
    txn_date = txn.date
    if isinstance(txn_date, datetime):
        date_str  = txn_date.strftime("%b %d, %Y")
        time_str  = txn_date.strftime("%I:%M %p")
    else:
        now = datetime.now()
        date_str = now.strftime("%b %d, %Y")
        time_str = now.strftime("%I:%M %p")

    total       = txn.total_amount
    change      = txn.change
    # VAT breakdown: total is VAT-inclusive (12%)
    # VAT Sales (VATable base) = total / 1.12
    # VAT Amount = total - vat_sales
    vat_sales   = total / 1.12
    vat_amount  = total - vat_sales

    DASH = "-" * 52

    # ── Build item rows ────────────────────────────────────────────────
    item_rows = ""
    for item in cart_items:
        sub    = item["quantity"] * item["unit_price"]
        qty    = str(item["quantity"])
        name   = item["product_name"]
        amt    = f"&#8369;{sub:,.2f}"
        item_rows += f"""
        <tr>
          <td style="padding:3px 0; font-size:12px; width:10%;">{qty}</td>
          <td style="padding:3px 8px; font-size:12px;">{name}</td>
          <td style="padding:3px 0; font-size:12px; text-align:right; width:28%; font-weight:bold;">{amt}</td>
        </tr>"""

    html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"/>
<style>
  body  {{ margin:0; padding:16px 20px;
           font-family:'Courier New',Courier,monospace;
           background:#FFFFFF; color:#111111; font-size:12px; }}
  .wrap {{ max-width:420px; margin:0 auto; }}
  .center {{ text-align:center; }}
  .bold   {{ font-weight:bold; }}
  .dash   {{ color:#555; letter-spacing:0px; }}
  table   {{ width:100%; border-collapse:collapse; }}
  td      {{ vertical-align:top; }}
  .rr     {{ text-align:right; font-weight:bold; }}
  .section-hdr {{ font-weight:bold; font-size:13px; }}
  .small  {{ font-size:11px; color:#333; }}
  .italic {{ font-style:italic; font-size:11px; }}
</style></head>
<body><div class="wrap">

  <!-- SHOP HEADER -->
  <div class="center">
    <div class="bold" style="font-size:15px;">TechServe</div>
    <div class="small">Computer Parts &amp; Services</div>
    <div class="small">Davao City</div>
  </div>

  <div class="dash">{DASH}</div>
  <div class="center bold" style="font-size:13px;">SALES RECEIPT</div>
  <div class="dash">{DASH}</div>

  <!-- TRANSACTION INFO -->
  <table style="margin-bottom:2px;">
    <tr><td class="bold">Transaction #:</td><td class="rr">{txn.id}</td></tr>
    <tr><td class="bold">Date:</td><td class="rr">{date_str}</td></tr>
    <tr><td class="bold">Time:</td><td class="rr">{time_str}</td></tr>
    <tr><td class="bold">Cashier:</td><td class="rr">{cashier_name}</td></tr>
  </table>

  <div class="dash">{DASH}</div>

  <!-- ITEMS TABLE -->
  <table>
    <thead>
      <tr>
        <th style="text-align:left; font-weight:bold; padding-bottom:4px; width:10%;">QTY</th>
        <th style="text-align:left; font-weight:bold; padding-bottom:4px;">ITEM</th>
        <th style="text-align:right; font-weight:bold; padding-bottom:4px; width:28%;">TOTAL</th>
      </tr>
    </thead>
    <tbody>
      {item_rows}
    </tbody>
  </table>

  <div class="dash">{DASH}</div>

  <!-- AMOUNTS DUE / VAT -->
  <table>
    <tr><td>AMOUNT DUE:</td>  <td class="rr">&#8369;{total:,.2f}</td></tr>
    <tr><td>VAT SALES:</td>   <td class="rr">&#8369;{vat_sales:,.2f}</td></tr>
    <tr><td>VAT 12%:</td>     <td class="rr">&#8369;{vat_amount:,.2f}</td></tr>
  </table>

  <div class="dash">{DASH}</div>

  <table>
    <tr>
      <td class="bold section-hdr">GRAND TOTAL</td>
      <td class="rr" style="font-size:13px; font-weight:bold;">&#8369;{total:,.2f}</td>
    </tr>
  </table>

  <div class="bold section-hdr" style="margin-top:6px;">PAYMENT INFO</div>
  <div class="dash">{DASH}</div>

  <table>
    <tr><td class="bold">Method:</td>           <td class="rr">{txn.payment_method}</td></tr>
    <tr><td class="bold">Amount Tendered:</td>  <td class="rr">&#8369;{amount_paid:,.2f}</td></tr>
    <tr><td class="bold">Change Given:</td>     <td class="rr">&#8369;{change:,.2f}</td></tr>
  </table>

  <div class="dash">{DASH}</div>

  <!-- FOOTER -->
  <div class="center" style="margin-top:10px;">
    <div>Thank You For Shopping With Us!</div>
    <div>Please Come Again.</div>
  </div>

  <div style="margin-top:10px; text-align:center;">
    <div class="italic">Keep this invoice for return/refund.</div>
    <div class="italic">Return/refund within 7 days from purchase date.</div>
  </div>

</div></body></html>"""
    return html


class ReceiptDialog(QDialog):
    def __init__(self, txn, cart_items, discount, amount_paid, parent=None, cashier_name=""):
        super().__init__(parent)
        self.setWindowTitle(f"Receipt #{txn.id:06d} — TechServe POS")
        self.setFixedSize(600, 860)
        self.setStyleSheet("QDialog { background: #F0F4F8; }")
        self.txn = txn
        self.cart_items = cart_items
        self.discount = discount
        self.amount_paid = amount_paid
        self._html = _build_receipt_html(txn, cart_items, discount, amount_paid, cashier_name)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        # ── Header bar ────────────────────────────────────────────────────
        bar = QFrame()
        bar.setObjectName("bar")
        bar.setStyleSheet(
            "QFrame#bar { background:#FFFFFF; border-radius:10px; border:1px solid #E2E8F0; }"
        )
        bar_h = QHBoxLayout(bar)
        bar_h.setContentsMargins(14, 10, 14, 10)
        ic = QLabel()
        ic.setPixmap(qta.icon("fa5s.receipt", color="#1565C0").pixmap(QSize(18, 18)))
        ic.setStyleSheet("background:transparent;")
        hl = QLabel(f"Sales Receipt  —  #{self.txn.id:06d}")
        hl.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        hl.setStyleSheet("color:#1A2B4A; background:transparent;")
        bar_h.addWidget(ic)
        bar_h.addSpacing(8)
        bar_h.addWidget(hl)
        bar_h.addStretch()
        layout.addWidget(bar)

        # ── Receipt preview (QTextBrowser renders HTML) ───────────────────
        self.browser = QTextBrowser()
        self.browser.setOpenExternalLinks(False)
        self.browser.setHtml(self._html)
        self.browser.setStyleSheet(
            "QTextBrowser {"
            "  background:#FFFFFF;"
            "  border:1.5px solid #CBD5E1;"
            "  border-radius:10px;"
            "  padding:0;"
            "}"
            "QScrollBar:vertical { background:#F1F5F9; width:7px; border-radius:4px; }"
            "QScrollBar::handle:vertical { background:#CBD5E1; border-radius:4px; }"
            "QScrollBar::handle:vertical:hover { background:#1565C0; }"
        )
        self.browser.setMinimumHeight(560)
        layout.addWidget(self.browser, stretch=1)

        # ── Action buttons ────────────────────────────────────────────────
        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)

        print_btn = QPushButton("  Print Receipt")
        print_btn.setIcon(qta.icon('fa5s.print', color='white'))
        print_btn.setIconSize(QSize(15, 15))
        print_btn.setFixedHeight(44)
        print_btn.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        print_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #1565C0, stop:1 #29ABE2);
                color: white; border: none; border-radius: 10px;
                font-weight: bold; padding: 0 18px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #1E79D6, stop:1 #34B8EC);
            }
            QPushButton:pressed { background: #0E4F96; }
        """)
        print_btn.clicked.connect(self._print_receipt)

        pdf_btn = QPushButton("  Save PDF")
        pdf_btn.setIcon(qta.icon('fa5s.file-pdf', color='#D97706'))
        pdf_btn.setIconSize(QSize(15, 15))
        pdf_btn.setFixedHeight(44)
        pdf_btn.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        pdf_btn.setStyleSheet("""
            QPushButton {
                background: #FFFBEB; color: #D97706;
                border: 1.5px solid #FDE68A;
                border-radius: 10px; font-weight: bold; padding: 0 18px;
            }
            QPushButton:hover { background: #FEF3C7; }
        """)
        pdf_btn.clicked.connect(self._save_pdf)

        close_btn = QPushButton("  Close")
        close_btn.setIcon(qta.icon('fa5s.times', color='#64748B'))
        close_btn.setIconSize(QSize(14, 14))
        close_btn.setFixedHeight(44)
        close_btn.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        close_btn.setStyleSheet("""
            QPushButton {
                background: #F1F5F9; color: #64748B;
                border: 1.5px solid #CBD5E1;
                border-radius: 10px; font-weight: bold; padding: 0 18px;
            }
            QPushButton:hover { background: #E2E8F0; color: #1A2B4A; }
        """)
        close_btn.clicked.connect(self.accept)

        btn_row.addWidget(print_btn)
        btn_row.addWidget(pdf_btn)
        btn_row.addWidget(close_btn)
        layout.addLayout(btn_row)

    def _print_receipt(self):
        try:
            from PyQt6.QtGui import QTextDocument
            printer = QPrinter(QPrinter.PrinterMode.HighResolution)
            dlg = QPrintDialog(printer, self)
            if dlg.exec() == QPrintDialog.DialogCode.Accepted:
                doc = QTextDocument()
                doc.setDefaultFont(QFont("Segoe UI", 10))
                doc.setHtml(self._html)
                doc.print_(printer)
                QMessageBox.information(self, "Printed",
                    "Receipt sent to printer successfully!")
        except Exception as e:
            QMessageBox.critical(self, "Print Error",
                f"Could not print receipt:\n{e}")

    def _save_pdf(self):
        default_name = f"TechServe_Receipt_{self.txn.id:06d}.pdf"
        path, _ = QFileDialog.getSaveFileName(
            self, "Save Receipt as PDF", default_name, "PDF Files (*.pdf)"
        )
        if not path:
            return
        try:
            from PyQt6.QtGui import QTextDocument
            from PyQt6.QtCore import QMarginsF
            printer = QPrinter(QPrinter.PrinterMode.HighResolution)
            printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
            printer.setOutputFileName(path)
            # 80 mm wide thermal receipt paper
            page_size = QPageSize(QSizeF(80, 200), QPageSize.Unit.Millimeter)
            layout = QPageLayout(
                page_size,
                QPageLayout.Orientation.Portrait,
                QMarginsF(4, 4, 4, 4),
                QPageLayout.Unit.Millimeter
            )
            printer.setPageLayout(layout)
            pdf_html = _build_pdf_html(
                self.txn, self.cart_items, self.discount,
                self.amount_paid
            )
            doc = QTextDocument()
            doc.setDefaultFont(QFont("Courier New", 9))
            doc.setPageSize(QSizeF(printer.pageRect(
                QPrinter.Unit.Point).size()))
            doc.setHtml(pdf_html)
            doc.print_(printer)
            QMessageBox.information(self, "Saved",
                f"Receipt saved as PDF!\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Save Error",
                f"Could not save PDF:\n{e}")


# ─────────────────────────────────────────────────────────────────────────────
# Post-Sale Action Dialog
# ─────────────────────────────────────────────────────────────────────────────

class SaleCompleteDialog(QDialog):
    """
    Shown immediately after a successful transaction.
    Offers: Print Receipt | Save as PDF | Cancel
    """
    def __init__(self, txn, cart_items, discount, amount_paid,
                 parent=None, cashier_name=""):
        super().__init__(parent)
        self.setWindowTitle("Sale Completed — TechServe POS")
        self.setFixedSize(420, 370)
        self.setStyleSheet("QDialog { background: #F0F4F8; }")
        self.txn = txn
        self.cart_items = cart_items
        self.discount = discount
        self.amount_paid = amount_paid
        self.cashier_name = cashier_name
        self._html = _build_receipt_html(
            txn, cart_items, discount, amount_paid, cashier_name
        )
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        # ── Success banner ────────────────────────────────────────────────
        banner = QFrame()
        banner.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #16A34A, stop:1 #22C55E);
                border-radius: 14px;
                border: none;
            }
        """)
        banner_v = QVBoxLayout(banner)
        banner_v.setContentsMargins(20, 18, 20, 18)
        banner_v.setSpacing(4)

        # Checkmark icon
        icon_lbl = QLabel()
        icon_lbl.setPixmap(
            qta.icon("fa5s.check-circle", color="white").pixmap(QSize(40, 40))
        )
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_lbl.setStyleSheet("background: transparent;")
        banner_v.addWidget(icon_lbl)

        sale_lbl = QLabel("Sale Completed!")
        sale_lbl.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        sale_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sale_lbl.setStyleSheet("color: #FFFFFF; background: transparent;")
        banner_v.addWidget(sale_lbl)

        layout.addWidget(banner)

        # ── Transaction summary card ──────────────────────────────────────
        info_frame = QFrame()
        info_frame.setObjectName("info")
        info_frame.setStyleSheet("""
            QFrame#info {
                background: #FFFFFF;
                border-radius: 12px;
                border: 1.5px solid #E2E8F0;
            }
        """)
        info_grid = QVBoxLayout(info_frame)
        info_grid.setContentsMargins(16, 12, 16, 12)
        info_grid.setSpacing(6)

        total = self.txn.total_amount
        change = self.txn.change

        for label, value, color in [
            ("Transaction #", f"#{self.txn.id:06d}", "#1A2B4A"),
            ("Total Amount",  f"₱{total:,.2f}",      "#16A34A"),
            ("Amount Paid",   f"₱{self.amount_paid:,.2f}", "#1565C0"),
            ("Change",        f"₱{change:,.2f}",     "#1565C0"),
        ]:
            row = QHBoxLayout()
            k = QLabel(label)
            k.setStyleSheet(
                "color: #64748B; font-size: 11px; font-weight: bold;"
                " background: transparent;"
            )
            v = QLabel(value)
            v.setAlignment(Qt.AlignmentFlag.AlignRight)
            v.setStyleSheet(
                f"color: {color}; font-size: 12px; font-weight: bold;"
                " background: transparent;"
            )
            row.addWidget(k)
            row.addStretch()
            row.addWidget(v)
            info_grid.addLayout(row)

        layout.addWidget(info_frame)

        # ── Action label ──────────────────────────────────────────────────
        prompt = QLabel("What would you like to do with the receipt?")
        prompt.setAlignment(Qt.AlignmentFlag.AlignCenter)
        prompt.setStyleSheet(
            "color: #64748B; font-size: 11px; background: transparent;"
        )
        prompt.setWordWrap(True)
        layout.addWidget(prompt)

        # ── Buttons ───────────────────────────────────────────────────────
        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)

        # Print Receipt
        print_btn = QPushButton("  Print Receipt")
        print_btn.setIcon(qta.icon("fa5s.print", color="white"))
        print_btn.setIconSize(QSize(15, 15))
        print_btn.setFixedHeight(44)
        print_btn.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        print_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #1565C0, stop:1 #29ABE2);
                color: white; border: none; border-radius: 10px;
                font-weight: bold; padding: 0 12px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #1E79D6, stop:1 #34B8EC);
            }
            QPushButton:pressed { background: #0E4F96; }
        """)
        print_btn.clicked.connect(self._print_receipt)

        # Save as PDF
        pdf_btn = QPushButton("  Save as PDF")
        pdf_btn.setIcon(qta.icon("fa5s.file-pdf", color="#D97706"))
        pdf_btn.setIconSize(QSize(15, 15))
        pdf_btn.setFixedHeight(44)
        pdf_btn.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        pdf_btn.setStyleSheet("""
            QPushButton {
                background: #FFFBEB; color: #D97706;
                border: 1.5px solid #FDE68A;
                border-radius: 10px; font-weight: bold; padding: 0 12px;
            }
            QPushButton:hover { background: #FEF3C7; }
        """)
        pdf_btn.clicked.connect(self._save_pdf)

        # Done / Close
        cancel_btn = QPushButton("  Done")
        cancel_btn.setIcon(qta.icon("fa5s.check", color="#64748B"))
        cancel_btn.setIconSize(QSize(13, 13))
        cancel_btn.setFixedHeight(44)
        cancel_btn.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        cancel_btn.setStyleSheet("""
            QPushButton {
                background: #F1F5F9; color: #64748B;
                border: 1.5px solid #CBD5E1;
                border-radius: 10px; font-weight: bold; padding: 0 12px;
            }
            QPushButton:hover { background: #E2E8F0; color: #1A2B4A; }
        """)
        cancel_btn.clicked.connect(self.accept)

        btn_row.addWidget(print_btn)
        btn_row.addWidget(pdf_btn)
        btn_row.addWidget(cancel_btn)
        layout.addLayout(btn_row)

    # ── Actions ───────────────────────────────────────────────────────────
    def _print_receipt(self):
        try:
            from PyQt6.QtGui import QTextDocument
            printer = QPrinter(QPrinter.PrinterMode.HighResolution)
            dlg = QPrintDialog(printer, self)
            if dlg.exec() == QPrintDialog.DialogCode.Accepted:
                doc = QTextDocument()
                doc.setDefaultFont(QFont("Courier New", 9))
                doc.setHtml(self._html)
                doc.print_(printer)
                QMessageBox.information(
                    self, "Printed", "Receipt sent to printer successfully!"
                )
        except Exception as e:
            QMessageBox.critical(self, "Print Error",
                                 f"Could not print receipt:\n{e}")

    def _save_pdf(self):
        default_name = f"TechServe_Receipt_{self.txn.id:06d}.pdf"
        path, _ = QFileDialog.getSaveFileName(
            self, "Save Receipt as PDF", default_name, "PDF Files (*.pdf)"
        )
        if not path:
            return
        try:
            from PyQt6.QtGui import QTextDocument
            from PyQt6.QtCore import QMarginsF
            printer = QPrinter(QPrinter.PrinterMode.HighResolution)
            printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
            printer.setOutputFileName(path)
            # 80 mm wide thermal receipt paper
            page_size = QPageSize(QSizeF(80, 200), QPageSize.Unit.Millimeter)
            layout = QPageLayout(
                page_size,
                QPageLayout.Orientation.Portrait,
                QMarginsF(4, 4, 4, 4),
                QPageLayout.Unit.Millimeter
            )
            printer.setPageLayout(layout)
            pdf_html = _build_pdf_html(
                self.txn, self.cart_items, self.discount,
                self.amount_paid, self.cashier_name
            )
            doc = QTextDocument()
            doc.setDefaultFont(QFont("Courier New", 9))
            doc.setPageSize(QSizeF(printer.pageRect(
                QPrinter.Unit.Point).size()))
            doc.setHtml(pdf_html)
            doc.print_(printer)
            QMessageBox.information(
                self, "Saved", f"Receipt saved as PDF!\n{path}"
            )
        except Exception as e:
            QMessageBox.critical(self, "Save Error",
                                 f"Could not save PDF:\n{e}")
