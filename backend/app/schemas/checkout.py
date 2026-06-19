from pydantic import BaseModel, EmailStr, Field


class CartItem(BaseModel):
    product_id: int
    quantity: int = Field(..., ge=1, le=99)


class CheckoutRequest(BaseModel):
    customer_name: str = Field(..., min_length=2, max_length=100, pattern=r"^[a-zA-Z ]+$")
    customer_email: EmailStr
    items: list[CartItem] = Field(..., min_length=1)


class CheckoutResponse(BaseModel):
    message: str
    order_id: str
