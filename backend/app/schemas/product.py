from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ProductBase(BaseModel):
    name: str = Field(..., min_length=3, max_length=200)
    description: str | None = Field(None, max_length=1000)
    price: Decimal = Field(..., ge=Decimal("0.01"), le=Decimal("999999.99"))
    material: str | None = Field(None, max_length=50)
    image_url: str
    category_id: int


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: str | None = Field(None, min_length=3, max_length=200)
    description: str | None = Field(None, max_length=1000)
    price: Decimal | None = Field(None, ge=Decimal("0.01"), le=Decimal("999999.99"))
    material: str | None = Field(None, max_length=50)
    image_url: str | None = None
    category_id: int | None = None


class ProductResponse(BaseModel):
    id: int
    name: str
    description: str | None = None
    price: float
    material: str | None = None
    image_url: str
    category_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
