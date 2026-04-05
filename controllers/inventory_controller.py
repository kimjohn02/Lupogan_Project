from models.product import Product
from database.db import get_session


def get_all_products():
    session = get_session()
    try:
        products = session.query(Product).all()
        session.expunge_all()
        return products
    finally:
        session.close()


def search_products(query: str):
    session = get_session()
    try:
        q = f"%{query}%"
        results = session.query(Product).filter(
            (Product.name.ilike(q)) |
            (Product.brand.ilike(q)) |
            (Product.category.ilike(q)) |
            (Product.barcode.ilike(q))
        ).all()
        session.expunge_all()
        return results
    finally:
        session.close()


def get_product_by_id(product_id):
    session = get_session()
    try:
        p = session.query(Product).get(product_id)
        if p:
            session.expunge(p)
        return p
    finally:
        session.close()


def add_product(data: dict):
    session = get_session()
    try:
        product = Product(**data)
        session.add(product)
        session.commit()
        return True
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()


def update_product(product_id, data: dict):
    session = get_session()
    try:
        product = session.query(Product).get(product_id)
        if product:
            for k, v in data.items():
                setattr(product, k, v)
            session.commit()
            return True
        return False
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()


def delete_product(product_id):
    session = get_session()
    try:
        product = session.query(Product).get(product_id)
        if product:
            session.delete(product)
            session.commit()
    finally:
        session.close()


def adjust_stock(product_id, quantity_change):
    """Pass negative value to decrease stock."""
    session = get_session()
    try:
        product = session.query(Product).get(product_id)
        if product:
            product.stock_quantity += quantity_change
            session.commit()
    finally:
        session.close()


def get_low_stock_products():
    session = get_session()
    try:
        products = session.query(Product).filter(
            Product.stock_quantity <= Product.reorder_level
        ).all()
        session.expunge_all()
        return products
    finally:
        session.close()


def get_products_by_category(category):
    """Returns products filtered by exact category name."""
    session = get_session()
    try:
        products = session.query(Product).filter(
            Product.category == category
        ).all()
        session.expunge_all()
        return products
    finally:
        session.close()
