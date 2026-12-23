from datetime import datetime

from fastapi import APIRouter, Depends, Query

from src.routers.deps import get_purchase_service, get_uow_dep
from src.schemas import (
    PurchaseCreate,
    PurchaseList,
    PurchaseResponse,
)
from src.services.purchases import PurchaseService
from src.uow import UnitOfWork

router = APIRouter(prefix='/purchases', tags=['purchases'])


@router.post('/', response_model=PurchaseResponse)
async def create_purchase_endpoint(
    payload: PurchaseCreate,
    service: PurchaseService = Depends(get_purchase_service),
    uow: UnitOfWork = Depends(get_uow_dep),
) -> PurchaseResponse:
    purchase = await service.create_purchase(
        product_id=str(payload.product_id),
        purchase_date=payload.purchase_date,
        qty=payload.qty,
        price=payload.price,
        external_id=payload.external_id,
    )
    return PurchaseResponse.model_validate(purchase)


@router.get('/', response_model=PurchaseList)
async def list_purchases(
    from_date: datetime | None = Query(None, alias='from'),
    to_date: datetime | None = Query(None, alias='to'),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    uow: UnitOfWork = Depends(get_uow_dep),
) -> PurchaseList:
    assert uow.purchases is not None
    result = await uow.purchases.get_multi_paginated(
        page=page,
        page_size=page_size,
        from_date=from_date,
        to_date=to_date,
        date_column='purchase_date',
    )
    return PurchaseList(
        items=[PurchaseResponse.model_validate(item) for item in result['items']],
        total=result['total'],
        page=result['page'],
        page_size=result['page_size'],
    )
