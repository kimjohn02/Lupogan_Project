from sqlalchemy import Column, Integer, String, Float, Text
from database.db import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(150), nullable=False)
    category = Column(String(80), nullable=False)
    brand = Column(String(80))
    description = Column(Text)
    barcode = Column(String(100), unique=True)
    price = Column(Float, nullable=False, default=0.0)
    stock_quantity = Column(Integer, nullable=False, default=0)
    reorder_level = Column(Integer, default=5)
    unit = Column(String(30), default="pcs")

    def __repr__(self):
        return f"<Product {self.name}>"
