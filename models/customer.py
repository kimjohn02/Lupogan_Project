from sqlalchemy import Column, Integer, String, Text
from database.db import Base


class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    phone = Column(String(30))
    email = Column(String(100))
    address = Column(Text)

    def __repr__(self):
        return f"<Customer {self.name}>"
