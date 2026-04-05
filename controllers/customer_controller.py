from models.customer import Customer
from database.db import get_session


def get_all_customers():
    session = get_session()
    try:
        customers = session.query(Customer).all()
        session.expunge_all()
        return customers
    finally:
        session.close()


def get_customer_by_id(customer_id):
    session = get_session()
    try:
        c = session.query(Customer).get(customer_id)
        if c:
            session.expunge(c)
        return c
    finally:
        session.close()


def add_customer(name, phone="", email="", address=""):
    session = get_session()
    try:
        customer = Customer(name=name, phone=phone, email=email, address=address)
        session.add(customer)
        session.commit()
        session.expunge(customer)
        return customer
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()


def update_customer(customer_id, data: dict):
    session = get_session()
    try:
        customer = session.query(Customer).get(customer_id)
        if customer:
            for k, v in data.items():
                setattr(customer, k, v)
            session.commit()
        return True
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()


def delete_customer(customer_id):
    session = get_session()
    try:
        customer = session.query(Customer).get(customer_id)
        if customer:
            session.delete(customer)
            session.commit()
    finally:
        session.close()


def search_customers(query: str):
    session = get_session()
    try:
        q = f"%{query}%"
        results = session.query(Customer).filter(
            (Customer.name.ilike(q)) |
            (Customer.phone.ilike(q)) |
            (Customer.email.ilike(q))
        ).all()
        session.expunge_all()
        return results
    finally:
        session.close()
