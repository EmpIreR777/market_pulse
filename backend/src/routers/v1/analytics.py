from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, Query

from src.routers.deps import get_uow_dep
from src.schemas import (
    AnalyticsSummary,
    DetailItem,
    DetailResponse,
    InventoryItem,
    MarketplaceAnalytics,
    ProductAnalytics,
    ProductAnalyticsList,
)
from src.services.analytics import (
    get_detail,
    get_inventory,
    get_marketplace_analytics,
    get_product_analytics_page,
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


@router.get('/products', response_model=ProductAnalyticsList)
async def products(
    from_date: datetime | None = Query(None, alias='from'),
    to_date: datetime | None = Query(None, alias='to'),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    uow: UnitOfWork = Depends(get_uow_dep),
) -> ProductAnalyticsList:
    data = await get_product_analytics_page(from_date, to_date, page, page_size, uow)
    return ProductAnalyticsList(
        items=[ProductAnalytics(**item) for item in data['items']],
        total=data['total'],
        page=data['page'],
        page_size=data['page_size'],
    )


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
    product_id: UUID = Query(...),
    from_date: datetime | None = Query(None, alias='from'),
    to_date: datetime | None = Query(None, alias='to'),
    uow: UnitOfWork = Depends(get_uow_dep),
) -> DetailResponse:
    data = await get_detail(str(product_id), from_date, to_date, uow)
    assert uow.products is not None
    product = await uow.products.get(product_id)
    return DetailResponse(
        product_name=product.name if product is not None else None,
        items=[DetailItem(**item) for item in data],
    )
