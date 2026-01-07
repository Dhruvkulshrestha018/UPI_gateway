from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from enum import Enum

class PaymentStatus(str, Enum):
    PENDING = "PENDING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"

class OrderCreate(BaseModel):
    order_id: str = Field(..., min_length=1, max_length=100)
    amount: float = Field(..., gt=0)
    merchant_upi_id: str = Field(..., min_length=3, max_length=100)
    merchant_name: str = Field(..., min_length=1, max_length=200)
    webhook_url: Optional[str] = None

class OrderResponse(BaseModel):
    id: int
    order_id: str
    amount: float
    merchant_upi_id: str
    merchant_name: str
    status: PaymentStatus
    created_at: datetime
    upi_link: str
    qr_code_url: str
    
    class Config:
        from_attributes = True

class PaymentConfirm(BaseModel):
    order_id: str
    utr_reference: str

class OrderStatus(BaseModel):
    order_id: str
    status: PaymentStatus
    amount: float
    merchant_name: str
    created_at: datetime
    utr_reference: Optional[str] = None