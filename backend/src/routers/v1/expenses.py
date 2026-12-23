from datetime import datetime

from fastapi import APIRouter, Depends, Query

from src.core.exceptions import AlreadyExistsError, NotFoundError, ValidationError
from src.models.sale import Sale
from src.routers.deps import get_uow_dep
from src.schemas import ExpenseCreate, ExpenseList, ExpenseResponse
from src.uow import UnitOfWork

router = APIRouter(prefix='/expenses', tags=['expenses'])


@router.post('/', response_model=ExpenseResponse)
async def create_expense_endpoint(
    payload: ExpenseCreate,
    uow: UnitOfWork = Depends(get_uow_dep),
) -> ExpenseResponse:
    assert uow.expenses is not None
    existing = await uow.expenses.get_by_external_id(payload.external_id)
    if existing is not None:
        raise AlreadyExistsError(f'Расход с external_id={payload.external_id} уже существует')

    assert uow.session is not None
    sale = await uow.session.get(Sale, payload.sale_id)
    if sale is None:
        raise NotFoundError(f'Продажа {payload.sale_id} не найдена')

    assert uow.products is not None
    product = await uow.products.get(payload.product_id)
    if product is None:
        raise NotFoundError(f'Товар {payload.product_id} не найден')
    if sale.product_id != payload.product_id or sale.marketplace != payload.marketplace:
        raise ValidationError('Товар и площадка расхода должны совпадать с продажей')

    assert uow.expenses is not None
    expense = await uow.expenses.create(
        sale_id=payload.sale_id,
        marketplace=payload.marketplace,
        product_id=payload.product_id,
        commission=payload.commission,
        logistics=payload.logistics,
        advertising=payload.advertising,
        external_id=payload.external_id,
    )
    expense.product = product
    expense.sale = sale

    await uow.commit()
    return ExpenseResponse.model_validate(expense)


@router.get('/', response_model=ExpenseList)
async def list_expenses(
    from_date: datetime | None = Query(None, alias='from'),
    to_date: datetime | None = Query(None, alias='to'),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    uow: UnitOfWork = Depends(get_uow_dep),
) -> ExpenseList:
    assert uow.expenses is not None
    result = await uow.expenses.get_multi_paginated(
        page=page,
        page_size=page_size,
        from_date=from_date,
        to_date=to_date,
        date_column='created_at',
    )
    return ExpenseList(
        items=[ExpenseResponse.model_validate(item) for item in result['items']],
        total=result['total'],
        page=result['page'],
        page_size=result['page_size'],
    )
