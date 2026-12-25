from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from src.app.api.dependencies import administrator
from src.app.db.session import get_db
from src.app.models.entities import Category, Product
from src.app.observability.telemetry import operation_span
from src.app.schemas.api import CategoryIn, CategoryOut, ProductIn, ProductOut

router = APIRouter(tags=["catalog"])


@router.get("/categories", response_model=list[CategoryOut])
@operation_span("categories.list")
def list_categories(db: Session = Depends(get_db)):
    return db.scalars(select(Category).order_by(Category.id)).all()


@router.get("/categories/{category_id}", response_model=CategoryOut)
def get_category(category_id: int, db: Session = Depends(get_db)):
    item = db.get(Category, category_id)
    if item is None:
        raise HTTPException(404, "Category not found")
    return item


@router.post("/categories", response_model=CategoryOut, status_code=201)
def create_category(data: CategoryIn, db: Session = Depends(get_db), _user=Depends(administrator)):
    item = Category(**data.model_dump()); db.add(item)
    try:
        db.commit()
    except IntegrityError:
        db.rollback(); raise HTTPException(409, "Category name already exists")
    db.refresh(item); return item


@router.put("/categories/{category_id}", response_model=CategoryOut)
def update_category(category_id: int, data: CategoryIn, db: Session = Depends(get_db), _user=Depends(administrator)):
    item = db.get(Category, category_id)
    if item is None: raise HTTPException(404, "Category not found")
    for key, value in data.model_dump().items(): setattr(item, key, value)
    try: db.commit()
    except IntegrityError: db.rollback(); raise HTTPException(409, "Category name already exists")
    db.refresh(item); return item


@router.delete("/categories/{category_id}", status_code=204)
def delete_category(category_id: int, db: Session = Depends(get_db), _user=Depends(administrator)):
    item = db.get(Category, category_id)
    if item is None: raise HTTPException(404, "Category not found")
    if item.products: raise HTTPException(409, "Move or delete category products first")
    db.delete(item); db.commit(); return Response(status_code=204)


@router.get("/products", response_model=list[ProductOut])
@operation_span("products.list")
def list_products(category_id: int | None = None, db: Session = Depends(get_db)):
    query = select(Product).order_by(Product.id)
    if category_id is not None: query = query.where(Product.category_id == category_id)
    return db.scalars(query).all()


@router.get("/products/{product_id}", response_model=ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db)):
    item = db.get(Product, product_id)
    if item is None:
        raise HTTPException(404, "Product not found")
    return item


@router.post("/products", response_model=ProductOut, status_code=201)
def create_product(data: ProductIn, db: Session = Depends(get_db), _user=Depends(administrator)):
    if db.get(Category, data.category_id) is None: raise HTTPException(404, "Category not found")
    item = Product(**data.model_dump()); db.add(item); db.commit(); db.refresh(item); return item


@router.put("/products/{product_id}", response_model=ProductOut)
def update_product(product_id: int, data: ProductIn, db: Session = Depends(get_db), _user=Depends(administrator)):
    item = db.get(Product, product_id)
    if item is None: raise HTTPException(404, "Product not found")
    if db.get(Category, data.category_id) is None: raise HTTPException(404, "Category not found")
    for key, value in data.model_dump().items(): setattr(item, key, value)
    db.commit(); db.refresh(item); return item


@router.delete("/products/{product_id}", status_code=204)
def delete_product(product_id: int, db: Session = Depends(get_db), _user=Depends(administrator)):
    item = db.get(Product, product_id)
    if item is None: raise HTTPException(404, "Product not found")
    db.delete(item)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Product is part of a previous order and cannot be deleted")
    return Response(status_code=204)


@router.get("/search", response_model=list[ProductOut])
@operation_span("search.products")
def search_products(q: str = Query(min_length=1, max_length=120), db: Session = Depends(get_db)):
    pattern = f"%{q}%"
    return db.scalars(select(Product).where(or_(Product.name.ilike(pattern), Product.description.ilike(pattern))).order_by(Product.id)).all()
