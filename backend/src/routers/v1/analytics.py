from datetime import datetime

from fastapi import APIRouter, Depends, Query

from src.routers.deps import get_uow_dep
from src.schemas import (
    AnalyticsSummary,
    DetailItem,
    DetailResponse,
    InventoryItem,
    MarketplaceAnalytics,
    ProductAnalytics,
)
from src.services.analytics import (
    get_detail,
    get_inventory,
    get_marketplace_analytics,
    get_product_analytics,
    get_summary,
)
from src.uow import UnitOfWork

router = APIRouter(prefix='/analytics', tags=['analytics'])


@router.get('/summary', response_model=AnalyticsSummary)
async def summary(
    from_date: datetime | None = Query(None, alias='from'),
    to_date: datetime | None = Query(None, alias='to'),
    uow: UnitOfWork = Depends(get_uow_dep),
) -> AnalyticsSummary:
    data = await get_summary(from_date, to_date, uow)
    return AnalyticsSummary(**data)


@router.get('/products', response_model=list[ProductAnalytics])
async def products(
    from_date: datetime | None = Query(None, alias='from'),
    to_date: datetime | None = Query(None, alias='to'),
    uow: UnitOfWork = Depends(get_uow_dep),
) -> list[ProductAnalytics]:
    data = await get_product_analytics(from_date, to_date, uow)
    return [ProductAnalytics(**item) for item in data]


@router.get('/marketplaces', response_model=list[MarketplaceAnalytics])
async def marketplaces(
    from_date: datetime | None = Query(None, alias='from'),
    to_date: datetime | None = Query(None, alias='to'),
    uow: UnitOfWork = Depends(get_uow_dep),
) -> list[MarketplaceAnalytics]:
    data = await get_marketplace_analytics(from_date, to_date, uow)
    return [MarketplaceAnalytics(**item) for item in data]


@router.get('/inventory', response_model=list[InventoryItem])
async def inventory(
    uow: UnitOfWork = Depends(get_uow_dep),
) -> list[InventoryItem]:
    data = await get_inventory(uow)
    return [InventoryItem(**item) for item in data]


@router.get('/detail', response_model=DetailResponse)
async def detail(
    product_id: str = Query(...),
    from_date: datetime | None = Query(None, alias='from'),
    to_date: datetime | None = Query(None, alias='to'),
    uow: UnitOfWork = Depends(get_uow_dep),
) -> DetailResponse:
    data = await get_detail(product_id, from_date, to_date, uow)
    return DetailResponse(items=[DetailItem(**item) for item in data])
