from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class AnalyticsSummary(BaseModel):
    revenue: int
    cost: int
    expenses: int
    profit: int
    margin: float


class ProductAnalytics(BaseModel):
    product_id: UUID
    revenue: int
    cost: int
    profit: int
    margin: float


class MarketplaceAnalytics(BaseModel):
    marketplace: str
    revenue: int
    cost: int
    profit: int
    margin: float


class InventoryItem(BaseModel):
    product_id: UUID
    qty_remaining: int
    cost: int


class DetailItem(BaseModel):
    sale_id: UUID
    sale_date: datetime
    qty: int
    unit_price: int
    revenue: int
    cost: int
    profit: int


class DetailResponse(BaseModel):
    items: list[DetailItem]
