from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ReturnedSale(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    product_id: UUID
    marketplace: str
    sale_date: datetime
    qty: int
    unit_price: int
    external_id: str


class ReturnResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    sale_id: UUID
    return_date: datetime
    qty: int
    reason: str
    external_id: str
    created_at: datetime
    sale: ReturnedSale


class ReturnList(BaseModel):
    items: list[ReturnResponse]
    total: int
    page: int
    page_size: int
