from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, EmailStr, Field

from app.models import OfferStatus, ProductRequestStatus, UserRole


class UserCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=6, max_length=80)
    role: UserRole


class UserOut(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    role: UserRole

    model_config = {"from_attributes": True}


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ProductRequestCreate(BaseModel):
    product_name: str = Field(min_length=2, max_length=180)
    description: str | None = None
    quantity: int = Field(gt=0)
    max_budget: Decimal | None = Field(default=None, gt=0)
    desired_delivery_date: date | None = None


class ProductRequestOut(BaseModel):
    id: int
    client_id: int
    product_name: str
    description: str | None
    quantity: int
    max_budget: Decimal | None
    desired_delivery_date: date | None
    status: ProductRequestStatus
    created_at: datetime

    model_config = {"from_attributes": True}


class OfferCreate(BaseModel):
    price: Decimal = Field(gt=0)
    delivery_days: int = Field(gt=0)
    message: str | None = None


class OfferOut(BaseModel):
    id: int
    product_request_id: int
    supplier_id: int
    price: Decimal
    delivery_days: int
    message: str | None
    status: OfferStatus
    client_counter_price: Decimal | None
    client_counter_message: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class CounterOfferCreate(BaseModel):
    counter_price: Decimal = Field(gt=0)
    message: str | None = None


class MessageOut(BaseModel):
    message: str
