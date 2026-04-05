from dataclasses import dataclass, field
from typing import List
from models.transaction import Transaction, TransactionItem
from models.product import Product
from database.db import get_session
from datetime import datetime


@dataclass
class TransactionResult:
    """Plain data object returned after a completed transaction.
    Safe to use after the DB session is closed — no lazy-loading."""
    id: int
    subtotal: float
    discount: float
    total_amount: float
    amount_paid: float
    change: float
    payment_method: str
    status: str
    date: object           # datetime
    notes: str
    customer_id: object    # int or None
    customer_name: str     # free-text name or ""
    cashier_id: object     # int or None


def process_transaction(cart_items: list, customer_id, cashier_id,
                         discount: float, payment_method: str,
                         amount_paid: float, notes: str = "",
                         customer_name: str = ""):
    """
    cart_items: list of dicts with keys: product_id, product_name, quantity, unit_price
    Returns a TransactionResult dataclass (safe to use after session closes).
    """
    session = get_session()
    try:
        subtotal = sum(i["quantity"] * i["unit_price"] for i in cart_items)
        total = max(subtotal - discount, 0)
        change = amount_paid - total

        txn = Transaction(
            customer_id=customer_id or None,
            customer_name=customer_name.strip() or None,
            cashier_id=cashier_id,
            subtotal=subtotal,
            discount=discount,
            total_amount=total,
            amount_paid=amount_paid,
            change=change,
            payment_method=payment_method,
            status="Completed",
            notes=notes,
            date=datetime.now()
        )
        session.add(txn)
        session.flush()  # get txn.id before closing session

        for item in cart_items:
            ti = TransactionItem(
                transaction_id=txn.id,
                product_id=item["product_id"],
                product_name=item["product_name"],
                quantity=item["quantity"],
                unit_price=item["unit_price"],
                subtotal=item["quantity"] * item["unit_price"]
            )
            session.add(ti)
            # Deduct stock
            product = session.query(Product).get(item["product_id"])
            if product:
                product.stock_quantity -= item["quantity"]

        session.commit()

        # ── Capture all fields BEFORE closing the session ──────────────────
        # This avoids SQLAlchemy "Instance is not bound to a Session" errors
        # when the receipt dialog tries to read txn attributes later.
        result = TransactionResult(
            id=txn.id,
            subtotal=txn.subtotal,
            discount=txn.discount,
            total_amount=txn.total_amount,
            amount_paid=txn.amount_paid,
            change=txn.change,
            payment_method=txn.payment_method,
            status=txn.status,
            date=txn.date,
            notes=txn.notes or "",
            customer_id=txn.customer_id,
            customer_name=txn.customer_name or "",
            cashier_id=txn.cashier_id,
        )
        return result
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()


def get_transaction_with_items(transaction_id):
    session = get_session()
    try:
        txn = session.query(Transaction).get(transaction_id)
        if txn:
            items = list(txn.items)
            session.expunge_all()
            return txn, items
        return None, []
    finally:
        session.close()


def get_today_transactions():
    from sqlalchemy import func
    session = get_session()
    try:
        today = datetime.now().date()
        txns = session.query(Transaction).filter(
            func.date(Transaction.date) == today
        ).all()
        session.expunge_all()
        return txns
    finally:
        session.close()


def get_transactions_by_range(start_date, end_date):
    from sqlalchemy import func
    session = get_session()
    try:
        txns = session.query(Transaction).filter(
            func.date(Transaction.date) >= start_date,
            func.date(Transaction.date) <= end_date
        ).order_by(Transaction.date.desc()).all()
        session.expunge_all()
        return txns
    finally:
        session.close()


def get_transactions_by_customer(customer_id):
    session = get_session()
    try:
        txns = session.query(Transaction).filter(
            Transaction.customer_id == customer_id
        ).order_by(Transaction.date.desc()).all()
        session.expunge_all()
        return txns
    finally:
        session.close()


def get_dashboard_stats():
    """Returns today's sales totals and 7-day chart data for the Dashboard."""
    from datetime import timedelta
    from sqlalchemy import func
    session = get_session()
    try:
        today = datetime.now().date()
        today_txns = session.query(Transaction).filter(
            func.date(Transaction.date) == today
        ).all()
        today_sales = sum(t.total_amount for t in today_txns)
        txn_count = len(today_txns)

        chart_labels, chart_values = [], []
        for i in range(6, -1, -1):
            day = today - timedelta(days=i)
            day_txns = session.query(Transaction).filter(
                func.date(Transaction.date) == day
            ).all()
            chart_labels.append(day.strftime("%a\n%m/%d"))
            chart_values.append(sum(t.total_amount for t in day_txns))

        return {
            "today_sales": today_sales,
            "txn_count": txn_count,
            "chart_labels": chart_labels,
            "chart_values": chart_values,
        }
    finally:
        session.close()


def get_sales_report(start_date, end_date):
    """Returns aggregated sales data for the Reports page."""
    from sqlalchemy import func
    session = get_session()
    try:
        txns = session.query(Transaction).filter(
            func.date(Transaction.date) >= start_date,
            func.date(Transaction.date) <= end_date
        ).order_by(Transaction.date.desc()).all()
        session.expunge_all()
        return {
            "transactions": txns,
            "total_sales": sum(t.total_amount for t in txns),
            "total_discounts": sum(t.discount for t in txns),
            "count": len(txns),
        }
    finally:
        session.close()


def get_best_selling_report(start_date, end_date):
    """Returns list of (product_name, qty_sold, revenue) sorted by qty descending."""
    from collections import defaultdict
    from sqlalchemy import func
    session = get_session()
    try:
        txns = session.query(Transaction).filter(
            func.date(Transaction.date) >= start_date,
            func.date(Transaction.date) <= end_date
        ).all()
        txn_ids = [t.id for t in txns]
        if not txn_ids:
            return []
        items = session.query(TransactionItem).filter(
            TransactionItem.transaction_id.in_(txn_ids)
        ).all()
        product_totals = defaultdict(lambda: {"qty": 0, "revenue": 0.0})
        for item in items:
            product_totals[item.product_name]["qty"] += item.quantity
            product_totals[item.product_name]["revenue"] += item.subtotal
        session.expunge_all()
        return [
            (name, data["qty"], data["revenue"])
            for name, data in sorted(
                product_totals.items(), key=lambda x: x[1]["qty"], reverse=True
            )
        ]
    finally:
        session.close()


def validate_cart_item(product_id, requested_qty):
    """Stock validation for POS. Returns (ok: bool, message: str)."""
    session = get_session()
    try:
        product = session.query(Product).get(product_id)
        if not product:
            return False, "Product not found."
        if product.stock_quantity <= 0:
            return False, f"'{product.name}' is out of stock."
        if requested_qty > product.stock_quantity:
            return False, f"Not enough stock. Only {product.stock_quantity} unit(s) available."
        return True, ""
    finally:
        session.close()
