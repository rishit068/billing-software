from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import date

class ProductCreate(BaseModel):
    name: str = Field(..., min_length=1)
    price: Optional[float] = None

    @field_validator("price", mode="before")
    @classmethod
    def parse_price(cls, v):
        if v == "" or v is None:
            return None
        try:
            val = float(v)
            if val < 0:
                raise ValueError("Price cannot be negative")
            return val
        except (TypeError, ValueError):
            return None

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    price: Optional[float] = None

    @field_validator("price", mode="before")
    @classmethod
    def parse_price(cls, v):
        if v == "" or v is None:
            return None
        try:
            val = float(v)
            if val < 0:
                raise ValueError("Price cannot be negative")
            return val
        except (TypeError, ValueError):
            return None

class InvoiceItemInput(BaseModel):
    product_name: str = Field(..., min_length=1)
    unit_price: float = Field(..., ge=0)
    quantity: int = Field(..., gt=0)

class InvoiceCreate(BaseModel):
    issued_to: str = Field(..., min_length=1)
    invoice_date: str = Field(...)
    receipt_no_override: Optional[str] = None  # User-customized receipt number (optional)
    items: List[InvoiceItemInput] = Field(..., min_length=1)
    courier_charge: float = Field(default=0.0, ge=0)
    courier_collected: bool = True
