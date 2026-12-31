import json
import uuid
from datetime import datetime
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.models import Order, OrderItem, Project, ProjectItem, Product, DeliveryOption, Notification
from backend.app.schemas.schemas import (
    OrderCreate,
    OrderResponse,
    DeliveryOptionResponse
)
from backend.app.services.delivery_service import DeliveryService

router = APIRouter(tags=["Orders & Logistics"])


@router.get("/delivery/options", response_model=List[DeliveryOptionResponse])
def get_delivery_options(db: Session = Depends(get_db)):
    """Fetch freight and delivery dispatch tiers."""
    db_options = db.query(DeliveryOption).filter(DeliveryOption.is_available == True).all()
    if not db_options:
        return DeliveryService.get_available_options()
    return db_options


def _format_order_response(order: Order) -> OrderResponse:
    tracking_timeline = DeliveryService.generate_tracking_timeline(
        order.created_at,
        order.order_status
    )
    return OrderResponse(
        id=order.id,
        order_number=order.order_number,
        user_id=order.user_id,
        project_id=order.project_id,
        customer_name=order.customer_name,
        customer_email=order.customer_email,
        customer_phone=order.customer_phone,
        shipping_address=order.shipping_address,
        city=order.city,
        pincode=order.pincode,
        delivery_method=order.delivery_method,
        delivery_charge=order.delivery_charge,
        subtotal=order.subtotal,
        total_amount=order.total_amount,
        payment_method=order.payment_method,
        payment_status=order.payment_status,
        order_status=order.order_status,
        tracking_timeline=tracking_timeline,
        created_at=order.created_at,
        items=order.items
    )


@router.get("/orders", response_model=List[OrderResponse])
def get_orders(db: Session = Depends(get_db)):
    """Fetch all recorded demo orders."""
    orders = db.query(Order).order_by(Order.created_at.desc()).all()
    return [_format_order_response(o) for o in orders]


@router.get("/orders/{id}", response_model=OrderResponse)
def get_order(id: int, db: Session = Depends(get_db)):
    """Fetch specific order with live tracking progress."""
    order = db.query(Order).filter(Order.id == id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found.")
    return _format_order_response(order)


@router.post("/orders", response_model=OrderResponse)
def create_order(data: OrderCreate, db: Session = Depends(get_db)):
    """
    Create a new demo order with simulated payment (UPI, Card, Net Banking, COD).
    Validates product stock and records consignment order in SQLite.
    """
    order_items_to_create = []
    subtotal = 0.0

    # If project_id provided, take items from project
    if data.project_id:
        proj = db.query(Project).filter(Project.id == data.project_id).first()
        if not proj or not proj.items:
            raise HTTPException(status_code=400, detail="The selected project workspace has no items to order.")

        for pi in proj.items:
            prod = pi.product
            if prod.stock_status == "Out of Stock":
                raise HTTPException(
                    status_code=400,
                    detail=f"Cannot checkout: '{prod.name}' is out of stock. Please remove it from your project."
                )
            item_total = pi.quantity * pi.unit_price
            subtotal += item_total
            order_items_to_create.append({
                "product_id": prod.id,
                "product_name": prod.name,
                "brand_name": prod.brand.name if prod.brand else "Generic",
                "price": pi.unit_price,
                "quantity": pi.quantity,
                "unit": prod.unit,
                "total_price": item_total
            })

    elif data.items and len(data.items) > 0:
        for item in data.items:
            prod = db.query(Product).filter(Product.id == item.product_id).first()
            if not prod:
                raise HTTPException(status_code=404, detail=f"Product ID {item.product_id} not found.")
            if prod.stock_status == "Out of Stock":
                raise HTTPException(
                    status_code=400,
                    detail=f"Cannot checkout: '{prod.name}' is out of stock."
                )
            item_total = item.quantity * prod.price
            subtotal += item_total
            order_items_to_create.append({
                "product_id": prod.id,
                "product_name": prod.name,
                "brand_name": prod.brand.name if prod.brand else "Generic",
                "price": prod.price,
                "quantity": item.quantity,
                "unit": prod.unit,
                "total_price": item_total
            })
    else:
        raise HTTPException(status_code=400, detail="Cannot create empty order. Please add materials first.")

    # Determine delivery charges
    delivery_charge = 450.0
    if "Express" in data.delivery_method:
        delivery_charge = 850.0
    elif "Urgent" in data.delivery_method:
        delivery_charge = 1450.0

    total_amount = subtotal + delivery_charge

    # Generate unique order number (e.g. ANX-2026-8921)
    short_id = uuid.uuid4().hex[:6].upper()
    order_num = f"ANX-2026-{short_id}"

    new_order = Order(
        order_number=order_num,
        user_id=1,
        project_id=data.project_id,
        customer_name=data.customer_name,
        customer_email=data.customer_email,
        customer_phone=data.customer_phone,
        shipping_address=data.shipping_address,
        city=data.city,
        pincode=data.pincode,
        delivery_method=data.delivery_method,
        delivery_charge=delivery_charge,
        subtotal=round(subtotal, 2),
        total_amount=round(total_amount, 2),
        payment_method=data.payment_method,
        payment_status="Paid (Simulated)",
        order_status="Confirmed",
        created_at=datetime.utcnow()
    )
    db.add(new_order)
    db.flush()

    for oi in order_items_to_create:
        order_item = OrderItem(
            order_id=new_order.id,
            product_id=oi["product_id"],
            product_name=oi["product_name"],
            brand_name=oi["brand_name"],
            price=oi["price"],
            quantity=oi["quantity"],
            unit=oi["unit"],
            total_price=oi["total_price"]
        )
        db.add(order_item)

    # Add confirmation notification
    notification = Notification(
        user_id=1,
        title=f"Order Confirmed: {order_num}",
        message=f"Your consignment of {len(order_items_to_create)} construction materials has been scheduled via {data.delivery_method}.",
        alert_type="success",
        link=f"/track/{new_order.id}"
    )
    db.add(notification)

    # Optional: Clear items from the project if checkout was from project
    if data.project_id:
        db.query(ProjectItem).filter(ProjectItem.project_id == data.project_id).delete()

    db.commit()
    db.refresh(new_order)

    return _format_order_response(new_order)
