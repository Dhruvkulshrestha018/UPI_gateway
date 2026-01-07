from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from . import models, schemas, crud, qr_generator
from .database import get_db, init_db
import httpx
import asyncio

app = FastAPI(title="UPI Payment Prototype", version="1.0.0")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database
@app.on_event("startup")
def on_startup():
    init_db()

async def send_webhook_callback(webhook_url: str, order_data: dict):
    """Send webhook callback asynchronously"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                webhook_url,
                json=order_data,
                timeout=10.0
            )
            if response.status_code == 200:
                return True
    except Exception as e:
        print(f"Webhook failed: {e}")
    return False

@app.post("/api/orders/", response_model=schemas.OrderResponse)
def create_order(order: schemas.OrderCreate, db: Session = Depends(get_db)):
    # Check if order already exists
    db_order = crud.get_order_by_order_id(db, order.order_id)
    if db_order:
        raise HTTPException(status_code=400, detail="Order ID already exists")
    
    # Create order
    db_order = crud.create_order(db, order)
    
    # Generate QR code and UPI link
    qr_code_base64, upi_link = qr_generator.generate_upi_qr_code(
        upi_id=order.merchant_upi_id,
        merchant_name=order.merchant_name,
        amount=order.amount,
        order_id=order.order_id
    )
    
    return {
        "id": db_order.id,
        "order_id": db_order.order_id,
        "amount": order.amount,
        "merchant_upi_id": db_order.merchant_upi_id,
        "merchant_name": db_order.merchant_name,
        "status": db_order.status,
        "created_at": db_order.created_at,
        "upi_link": upi_link,
        "qr_code_url": qr_code_base64
    }

@app.get("/api/orders/{order_id}", response_model=schemas.OrderStatus)
def get_order_status(order_id: str, db: Session = Depends(get_db)):
    db_order = crud.get_order_by_order_id(db, order_id)
    if not db_order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    return {
        "order_id": db_order.order_id,
        "status": db_order.status,
        "amount": db_order.amount / 100,  # Convert paise to rupees
        "merchant_name": db_order.merchant_name,
        "created_at": db_order.created_at,
        "utr_reference": db_order.utr_reference
    }

@app.post("/api/payments/confirm/")
def confirm_payment(
    payment: schemas.PaymentConfirm,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    db_order = crud.get_order_by_order_id(db, payment.order_id)
    if not db_order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    if db_order.status == schemas.PaymentStatus.SUCCESS:
        raise HTTPException(status_code=400, detail="Payment already confirmed")
    
    # Update order status
    updated_order = crud.update_order_status(
        db, payment.order_id, schemas.PaymentStatus.SUCCESS, payment.utr_reference
    )
    
    # Prepare webhook data
    order_data = {
        "order_id": updated_order.order_id,
        "status": updated_order.status,
        "amount": updated_order.amount / 100,
        "merchant_upi_id": updated_order.merchant_upi_id,
        "utr_reference": updated_order.utr_reference,
        "timestamp": updated_order.updated_at.isoformat()
    }
    
    # Send webhook callback if configured
    if updated_order.webhook_url and not updated_order.callback_sent:
        background_tasks.add_task(send_webhook_callback, updated_order.webhook_url, order_data)
        # Mark as sent
        updated_order.callback_sent = 1
        db.commit()
    
    return {
        "message": "Payment confirmed successfully",
        "order_id": updated_order.order_id,
        "status": updated_order.status,
        "utr_reference": updated_order.utr_reference
    }

@app.get("/api/orders/")
def list_orders(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    orders = crud.get_all_orders(db, skip=skip, limit=limit)
    return [
        {
            "order_id": order.order_id,
            "amount": order.amount / 100,
            "status": order.status,
            "merchant_name": order.merchant_name,
            "created_at": order.created_at,
            "utr_reference": order.utr_reference
        }
        for order in orders
    ]

@app.get("/health")
def health_check():
    return {"status": "healthy"}