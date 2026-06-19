from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.inventory import Inventory
from app.schemas.inventory import InventoryUpdate


def get_inventory_by_product(db: Session, product_id: int) -> Inventory | None:
    return db.query(Inventory).filter(Inventory.product_id == product_id).first()


def update_inventory(db: Session, product_id: int, schema: InventoryUpdate) -> Inventory | None:
    inventory = get_inventory_by_product(db, product_id)
    if inventory is None:
        return None
    inventory.quantity_available = schema.quantity_available
    inventory.last_updated = datetime.now(timezone.utc)
    db.commit()
    db.refresh(inventory)
    return inventory
