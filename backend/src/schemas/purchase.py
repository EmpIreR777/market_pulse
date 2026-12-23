from datetime import datetime
from uuid import UUID

from pydantic import AliasPath, BaseModel, ConfigDict, Field


class PurchaseCreate(BaseModel):
    product_id: UUID
    purchase_date: datetime
    qty: int = Field(..., gt=0)
    price: int = Field(..., gt=0)
    external_id: str = Field(..., min_length=1, max_length=128)


class PurchaseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    product_id: UUID
    product_name: str = Field(validation_alias=AliasPath('product', 'name'))
    purchase_date: datetime
    qty: int
    price: int
    external_id: str
    created_at: datetime
    updated_at: datetime


class PurchaseList(BaseModel):
    items: list[PurchaseResponse]
    total: int
    page: int
    page_size: int
