from sqlalchemy import Column, Integer, String, DateTime, Enum, Text
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
import enum
from .database import Base
# Base = declarative_base()

class PaymentStatus(str, enum.Enum):
    PENDING = "PENDING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"

class Order(Base):
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(String(100), unique=True, index=True, nullable=False)
    amount = Column(Integer, nullable=False)  # Amount in paise
    merchant_upi_id = Column(String(100), nullable=False)
    merchant_name = Column(String(200), nullable=False)
    status = Column(Enum(PaymentStatus), default=PaymentStatus.PENDING)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    utr_reference = Column(String(100), nullable=True)
    webhook_url = Column(Text, nullable=True)
    callback_sent = Column(Integer, default=0)  # 0 = not sent, 1 = sent