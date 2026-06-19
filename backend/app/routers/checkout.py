import uuid

from fastapi import APIRouter

from app.schemas.checkout import CheckoutRequest, CheckoutResponse

router = APIRouter(tags=["Checkout"])


@router.post("/checkout", response_model=CheckoutResponse)
def checkout(body: CheckoutRequest):
    order_id = str(uuid.uuid4())
    return CheckoutResponse(
        message=f"Order placed successfully",
        order_id=order_id,
    )
