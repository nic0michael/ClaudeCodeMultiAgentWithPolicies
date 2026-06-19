from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.crud.inventory import get_inventory_by_product, update_inventory
from app.db.session import get_db
from app.schemas.inventory import InventoryResponse, InventoryUpdate

router = APIRouter(tags=["Inventory"])


@router.get("/inventory/{product_id}", response_model=InventoryResponse)
def read_inventory(product_id: int, db: Session = Depends(get_db)):
    inventory = get_inventory_by_product(db, product_id)
    if inventory is None:
        raise HTTPException(status_code=404, detail="Inventory not found for product")
    return inventory


@router.put("/inventory/{product_id}", response_model=InventoryResponse)
def update_product_inventory(
    product_id: int, body: InventoryUpdate, db: Session = Depends(get_db)
):
    inventory = update_inventory(db, product_id, body)
    if inventory is None:
        raise HTTPException(status_code=404, detail="Inventory not found for product")
    return inventory
