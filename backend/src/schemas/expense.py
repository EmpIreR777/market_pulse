from datetime import datetime
from uuid import UUID

from pydantic import AliasPath, BaseModel, ConfigDict, Field


class ExpenseCreate(BaseModel):
    sale_id: UUID
    marketplace: str = Field(..., min_length=1, max_length=32)
    product_id: UUID
    commission: int = Field(..., ge=0)
    logistics: int = Field(..., ge=0)
    advertising: int = Field(..., ge=0)
    external_id: str = Field(..., min_length=1, max_length=128)


class ExpenseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    sale_id: UUID
    marketplace: str
    product_id: UUID
    product_name: str = Field(validation_alias=AliasPath('product', 'name'))
    commission: int
    logistics: int
    advertising: int
    external_id: str
    created_at: datetime


class ExpenseList(BaseModel):
    items: list[ExpenseResponse]
    total: int
    page: int
    page_size: int
