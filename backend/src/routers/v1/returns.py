from datetime import datetime

from fastapi import APIRouter, Depends, Query

from src.routers.deps import get_uow_dep
from src.schemas import ReturnList, ReturnResponse
from src.uow import UnitOfWork

router = APIRouter(prefix='/returns', tags=['returns'])


@router.get('/', response_model=ReturnList)
async def list_returns(
    from_date: datetime | None = Query(None, alias='from'),
    to_date: datetime | None = Query(None, alias='to'),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    uow: UnitOfWork = Depends(get_uow_dep),
) -> ReturnList:
    assert uow.returns is not None
    result = await uow.returns.get_multi_paginated(
        page=page,
        page_size=page_size,
        from_date=from_date,
        to_date=to_date,
        date_column='return_date',
    )
    return ReturnList(
        items=[ReturnResponse.model_validate(item) for item in result['items']],
        total=result['total'],
        page=result['page'],
        page_size=result['page_size'],
    )
