from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from src.app.api.dependencies import current_user
from src.app.core.security import hash_password, issue_token, verify_password
from src.app.db.session import get_db
from src.app.models.entities import CartItem, Product, User
from src.app.schemas.api import CartAdd, CartLine, LoginIn, RegisterIn, TokenOut

router = APIRouter(tags=["accounts and cart"])


@router.post("/auth/register", status_code=201)
def register(data: RegisterIn, db: Session = Depends(get_db)):
    email = data.email.lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(409, "An account with this email already exists")
    user = User(email=email, password_hash=hash_password(data.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        # The unique email index also protects simultaneous registrations.
        db.rollback()
        raise HTTPException(409, "An account with this email already exists")
    return {"message": "Account created"}


@router.post("/auth/login", response_model=TokenOut)
def login(data: LoginIn, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == data.email.lower()))
    if user is None or not verify_password(data.password, user.password_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Incorrect email or password", headers={"WWW-Authenticate": "Bearer"})
    return TokenOut(access_token=issue_token(user.id))


@router.get("/cart", response_model=list[CartLine])
def get_cart(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return db.scalars(select(CartItem).where(CartItem.user_id == user.id).order_by(CartItem.id)).all()


@router.post("/cart/items", response_model=CartLine, status_code=201)
def add_to_cart(data: CartAdd, user: User = Depends(current_user), db: Session = Depends(get_db)):
    # Serialize writes to this user's cart so simultaneous adds cannot create duplicate lines.
    db.scalar(select(User).where(User.id == user.id).with_for_update())
    product = db.get(Product, data.product_id)
    if product is None: raise HTTPException(404, "Product not found")
    if data.quantity > product.inventory: raise HTTPException(409, "Requested quantity exceeds available inventory")
    line = db.scalar(select(CartItem).where(CartItem.user_id == user.id, CartItem.product_id == data.product_id).with_for_update())
    if line:
        if line.quantity + data.quantity > product.inventory: raise HTTPException(409, "Requested quantity exceeds available inventory")
        line.quantity += data.quantity
    else:
        line = CartItem(user_id=user.id, product_id=data.product_id, quantity=data.quantity); db.add(line)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Cart changed concurrently; please retry")
    db.refresh(line)
    return line


@router.delete("/cart/items/{item_id}", status_code=204)
def remove_from_cart(item_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    line = db.scalar(select(CartItem).where(CartItem.id == item_id, CartItem.user_id == user.id))
    if line is None: raise HTTPException(404, "Cart item not found")
    db.delete(line); db.commit()
