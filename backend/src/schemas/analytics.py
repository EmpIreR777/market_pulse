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
    product_name: str
    revenue: int
    cost: int
    expenses: int
    profit: int
    margin: float


class ProductAnalyticsList(BaseModel):
    items: list[ProductAnalytics]
    total: int
    page: int
    page_size: int


class MarketplaceAnalytics(BaseModel):
    marketplace: str
    revenue: int
    cost: int
    expenses: int
    profit: int
    margin: float


class InventoryItem(BaseModel):
    product_id: UUID
    product_name: str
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
    product_name: str | None = None
    items: list[DetailItem]
