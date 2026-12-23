from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, Query

from src.routers.deps import get_analytics_service
from src.schemas import (
    AnalyticsSummary,
    DetailItem,
    DetailResponse,
    InventoryItem,
    MarketplaceAnalytics,
    ProductAnalytics,
    ProductAnalyticsList,
)
from src.services.analytics import AnalyticsService

router = APIRouter(prefix='/analytics', tags=['analytics'])


@router.get('/summary', response_model=AnalyticsSummary)
async def summary(
    from_date: datetime | None = Query(None, alias='from'),
    to_date: datetime | None = Query(None, alias='to'),
    service: AnalyticsService = Depends(get_analytics_service),
) -> AnalyticsSummary:
    data = await service.get_summary(from_date, to_date)
    return AnalyticsSummary(**data)


@router.get('/products', response_model=ProductAnalyticsList)
async def products(
    from_date: datetime | None = Query(None, alias='from'),
    to_date: datetime | None = Query(None, alias='to'),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    service: AnalyticsService = Depends(get_analytics_service),
) -> ProductAnalyticsList:
    data = await service.get_product_analytics_page(from_date, to_date, page, page_size)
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
    service: AnalyticsService = Depends(get_analytics_service),
) -> list[MarketplaceAnalytics]:
    data = await service.get_marketplace_analytics(from_date, to_date)
    return [MarketplaceAnalytics(**item) for item in data]


@router.get('/inventory', response_model=list[InventoryItem])
async def inventory(
    to_date: datetime | None = Query(None, alias='to'),
    service: AnalyticsService = Depends(get_analytics_service),
) -> list[InventoryItem]:
    data = await service.get_inventory(to_date)
    return [InventoryItem(**item) for item in data]


@router.get('/detail', response_model=DetailResponse)
async def detail(
    product_id: UUID = Query(...),
    from_date: datetime | None = Query(None, alias='from'),
    to_date: datetime | None = Query(None, alias='to'),
    service: AnalyticsService = Depends(get_analytics_service),
) -> DetailResponse:
    data = await service.get_detail(str(product_id), from_date, to_date)
    return DetailResponse(
        product_name=await service.get_product_name(product_id),
        items=[DetailItem(**item) for item in data],
    )
