from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase


DB_HOST = "localhost"
DB_PORT = 3306
DB_USER = "root"
DB_PASSWORD = ""          
DB_NAME = "techserve_db"

DB_URL = (
    f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    "?charset=utf8mb4"
)

engine = create_engine(DB_URL, echo=False, pool_pre_ping=True)
Session = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


def get_session():
    return Session()


def init_db():
    from models.user import User
    from models.product import Product
    from models.customer import Customer
    from models.transaction import Transaction, TransactionItem
    from models.service import Service, ServiceJob
    Base.metadata.create_all(engine)
    _seed_default_admin()


def _seed_default_admin():
    import bcrypt
    from models.user import User
    session = get_session()
    try:
        existing = session.query(User).filter_by(username="admin").first()
        if not existing:
            hashed = bcrypt.hashpw("admin123".encode(), bcrypt.gensalt()).decode()
            admin = User(username="admin", password_hash=hashed, role="admin",
                         full_name="Administrator")
            session.add(admin)
            session.commit()
    finally:
        session.close()
