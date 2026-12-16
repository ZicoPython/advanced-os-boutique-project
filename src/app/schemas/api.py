"""Request and response shapes used by the HTTP API."""
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class CategoryIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str | None = None


class CategoryOut(CategoryIn, ORMModel):
    id: int


class ProductIn(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    description: str | None = None
    price: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    inventory: int = Field(ge=0)
    category_id: int


class ProductOut(ProductIn, ORMModel):
    id: int


class RegisterIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginIn(RegisterIn):
    pass


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class CartAdd(BaseModel):
    product_id: int
    quantity: int = Field(gt=0, le=100)


class CartLine(ORMModel):
    id: int
    product_id: int
    quantity: int


class OrderLineOut(ORMModel):
    product_id: int
    product_name: str
    unit_price: Decimal
    quantity: int


class OrderOut(ORMModel):
    id: int
    user_id: int
    status: str
    total: Decimal
    created_at: datetime
    items: list[OrderLineOut]
