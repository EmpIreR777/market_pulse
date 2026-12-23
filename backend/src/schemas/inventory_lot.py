from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class InventoryLotResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    purchase_id: UUID
    product_id: UUID
    qty_initial: int
    qty_remaining: int
    unit_price: int
    purchase_date: datetime
    created_at: datetime
