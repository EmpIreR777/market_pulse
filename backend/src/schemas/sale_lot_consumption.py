from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class SaleLotConsumptionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    sale_id: UUID
    lot_id: UUID
    qty: int
    unit_price: int
    cost: int
    created_at: datetime
