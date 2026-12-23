from datetime import datetime

from fastapi import APIRouter, Depends, Query

from src.routers.deps import get_sales_service, get_uow_dep
from src.schemas import SaleCreate, SaleList, SaleResponse
from src.services.sales import SalesService
from src.uow import UnitOfWork

router = APIRouter(prefix='/sales', tags=['sales'])


@router.post('/', response_model=SaleResponse)
async def create_sale_endpoint(
    payload: SaleCreate,
    service: SalesService = Depends(get_sales_service),
    uow: UnitOfWork = Depends(get_uow_dep),
) -> SaleResponse:
    sale = await service.create_sale(
        product_id=str(payload.product_id),
        marketplace=payload.marketplace,
        sale_date=payload.sale_date,
        qty=payload.qty,
        unit_price=payload.unit_price,
        external_id=payload.external_id,
    )
    return SaleResponse.model_validate(sale)


@router.get('/', response_model=SaleList)
async def list_sales(
    from_date: datetime | None = Query(None, alias='from'),
    to_date: datetime | None = Query(None, alias='to'),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    uow: UnitOfWork = Depends(get_uow_dep),
) -> SaleList:
    assert uow.sales is not None
    result = await uow.sales.get_multi_paginated(
        page=page,
        page_size=page_size,
        from_date=from_date,
        to_date=to_date,
        date_column='sale_date',
    )
    return SaleList(
        items=[SaleResponse.model_validate(item) for item in result['items']],
        total=result['total'],
        page=result['page'],
        page_size=result['page_size'],
    )
