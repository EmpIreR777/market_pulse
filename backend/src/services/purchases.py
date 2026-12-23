from datetime import datetime
from typing import Any
from uuid import UUID

from src.core.exceptions import AlreadyExistsError, NotFoundError
from src.models.product import Product
from src.models.purchase import Purchase
from src.uow import UnitOfWork


async def create_purchase(
    product_id: str,
    purchase_date: datetime,
    qty: int,
    price: int,
    external_id: str,
    uow: UnitOfWork,
) -> Purchase:
    """Добавить поступление товара: создать Purchase + InventoryLot."""
    assert uow.purchases is not None
    existing = await uow.purchases.get_by_external_id(external_id)
    if existing is not None:
        raise AlreadyExistsError(f'Поступление с external_id={external_id} уже существует')

    assert uow.session is not None
    product_result: Any = await uow.session.get(Product, UUID(product_id))
    if product_result is None:
        raise NotFoundError(f'Товар {product_id} не найден')

    assert uow.purchases is not None
    purchase = await uow.purchases.create(
        product_id=UUID(product_id),
        purchase_date=purchase_date,
        qty=qty,
        price=price,
        external_id=external_id,
    )
    purchase.product = product_result

    assert uow.inventory_lots is not None
    await uow.inventory_lots.create(
        purchase_id=purchase.id,
        product_id=UUID(product_id),
        qty_initial=qty,
        qty_remaining=qty,
        unit_price=price,
        purchase_date=purchase_date,
    )

    await uow.commit()
    return purchase
