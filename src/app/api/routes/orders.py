from decimal import Decimal
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload
from src.app.api.dependencies import administrator, current_user
from src.app.db.session import get_db
from src.app.models.entities import CartItem, Order, OrderItem, Product, User
from src.app.observability.telemetry import operation_span
from src.app.schemas.api import OrderOut

router = APIRouter(prefix="/orders", tags=["orders"])
admin_router = APIRouter(prefix="/admin", tags=["administration"])


@admin_router.get("/orders", response_model=list[OrderOut])
def list_all_orders(_admin: User = Depends(administrator), db: Session = Depends(get_db)):
    """Allow administrators to review orders across customer accounts."""
    return db.scalars(select(Order).options(selectinload(Order.items)).order_by(Order.id)).all()


def owned_order(db: Session, order_id: int, user_id: int, *, lock: bool = False) -> Order:
    query = select(Order).options(selectinload(Order.items)).where(Order.id == order_id, Order.user_id == user_id)
    if lock:
        query = query.with_for_update()
    order = db.scalar(query)
    if order is None: raise HTTPException(404, "Order not found")
    return order


@router.post("", response_model=OrderOut, status_code=201)
@operation_span("orders.checkout")
def checkout(user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Place a cart order and decrement stock in one database transaction."""
    try:
        cart = db.scalars(select(CartItem).where(CartItem.user_id == user.id).order_by(CartItem.product_id).with_for_update()).all()
        if not cart: raise HTTPException(400, "Cart is empty")
        product_ids = [line.product_id for line in cart]
        products = db.scalars(select(Product).where(Product.id.in_(product_ids)).order_by(Product.id).with_for_update()).all()
        by_id = {product.id: product for product in products}
        total = Decimal("0.00")
        rows = []
        for line in cart:
            product = by_id.get(line.product_id)
            if product is None or product.inventory < line.quantity:
                raise HTTPException(409, "Insufficient inventory to complete checkout")
            total += product.price * line.quantity
            rows.append((product, line.quantity))
        order = Order(user_id=user.id, status="placed", total=total)
        db.add(order); db.flush()
        for product, quantity in rows:
            product.inventory -= quantity
            order.items.append(OrderItem(product_id=product.id, product_name=product.name, unit_price=product.price, quantity=quantity))
        for line in cart: db.delete(line)
        db.commit()
        return owned_order(db, order.id, user.id)
    except Exception:
        db.rollback()
        raise


@router.get("", response_model=list[OrderOut])
def list_orders(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return db.scalars(select(Order).options(selectinload(Order.items)).where(Order.user_id == user.id).order_by(Order.id)).all()


@router.get("/{order_id}", response_model=OrderOut)
def get_order(order_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return owned_order(db, order_id, user.id)


@router.put("/{order_id}", response_model=OrderOut)
def update_order(order_id: int, status: Literal["cancelled"], user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Allow order cancellation while keeping inventory consistent."""
    order = owned_order(db, order_id, user.id, lock=True)
    if order.status != "placed": raise HTTPException(409, "Only placed orders can be cancelled")
    try:
        for line in order.items:
            product = db.scalar(select(Product).where(Product.id == line.product_id).with_for_update())
            if product: product.inventory += line.quantity
        order.status = "cancelled"; db.commit()
        return owned_order(db, order_id, user.id)
    except Exception:
        db.rollback(); raise


@router.delete("/{order_id}", status_code=204)
def delete_order(order_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    order = owned_order(db, order_id, user.id, lock=True)
    if order.status == "placed":
        for line in order.items:
            product = db.scalar(select(Product).where(Product.id == line.product_id).with_for_update())
            if product: product.inventory += line.quantity
    db.delete(order); db.commit(); return Response(status_code=204)
