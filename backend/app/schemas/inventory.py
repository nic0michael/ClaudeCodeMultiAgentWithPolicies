from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class InventoryUpdate(BaseModel):
    quantity_available: int = Field(..., ge=0, le=9999)


class InventoryResponse(BaseModel):
    id: int
    product_id: int
    quantity_available: int
    last_updated: datetime

    model_config = ConfigDict(from_attributes=True)
