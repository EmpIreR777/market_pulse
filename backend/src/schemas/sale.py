from datetime import datetime
from uuid import UUID

from pydantic import AliasPath, BaseModel, ConfigDict, Field


class SaleCreate(BaseModel):
    product_id: UUID
    marketplace: str = Field(..., min_length=1, max_length=32)
    sale_date: datetime
    qty: int = Field(..., gt=0)
    unit_price: int = Field(..., gt=0)
    external_id: str = Field(..., min_length=1, max_length=128)


class SaleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    product_id: UUID
    product_name: str = Field(validation_alias=AliasPath('product', 'name'))
    marketplace: str
    sale_date: datetime
    qty: int
    unit_price: int
    external_id: str
    created_at: datetime
    updated_at: datetime


class SaleList(BaseModel):
    items: list[SaleResponse]
    total: int
    page: int
    page_size: int
