from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from database.db import Base


class Service(Base):
    __tablename__ = "services"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(150), nullable=False)
    description = Column(Text)
    price = Column(Float, default=0.0)
    duration_hours = Column(Float, default=1.0)

    def __repr__(self):
        return f"<Service {self.name}>"


class ServiceJob(Base):
    __tablename__ = "service_jobs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=True)
    technician = Column(String(100))
    device_description = Column(String(200))
    issue = Column(Text)
    diagnosis = Column(Text)
    status = Column(String(30), default="Pending")
    # Pending | In Progress | Completed | Released | Cancelled
    cost = Column(Float, default=0.0)
    parts_used = Column(Text, nullable=True)
    date_in = Column(DateTime, default=datetime.now)
    date_out = Column(DateTime, nullable=True)
    notes = Column(Text)

    customer = relationship("Customer", foreign_keys=[customer_id])

    def __repr__(self):
        return f"<ServiceJob #{self.id} {self.status}>"
