from sqlalchemy.orm import Session
from . import models, schemas
from datetime import datetime

def create_order(db: Session, order: schemas.OrderCreate):
    # Convert amount to paise (integer)
    amount_in_paise = int(order.amount * 100)
    
    db_order = models.Order(
        order_id=order.order_id,
        amount=amount_in_paise,
        merchant_upi_id=order.merchant_upi_id,
        merchant_name=order.merchant_name,
        webhook_url=order.webhook_url
    )
    db.add(db_order)
    db.commit()
    db.refresh(db_order)
    return db_order

def get_order_by_order_id(db: Session, order_id: str):
    return db.query(models.Order).filter(models.Order.order_id == order_id).first()

def update_order_status(db: Session, order_id: str, status: str, utr_reference: str = None):
    order = get_order_by_order_id(db, order_id)
    if order:
        order.status = status
        order.updated_at = datetime.utcnow()
        if utr_reference:
            order.utr_reference = utr_reference
        db.commit()
        db.refresh(order)
    return order

def get_all_orders(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Order).offset(skip).limit(limit).all()