from datetime import datetime
from typing import Any
from uuid import UUID

from src.core.exceptions import AlreadyExistsError, NotFoundError
from src.models.product import Product
from src.models.sale import Sale
from src.services.fifo import consume_fifo, create_sale_lot_consumptions
from src.uow import UnitOfWork


async def create_sale(
    product_id: str,
    marketplace: str,
    sale_date: datetime,
    qty: int,
    unit_price: int,
    external_id: str,
    uow: UnitOfWork,
) -> Sale:
    """Добавить продажу товара: создать Sale + FIFO-списание + SaleLotConsumption."""
    assert uow.sales is not None
    existing = await uow.sales.get_by_external_id(external_id)
    if existing is not None:
        raise AlreadyExistsError(f'Продажа с external_id={external_id} уже существует')

    product_uuid = UUID(product_id)
    assert uow.session is not None
    product_result: Any = await uow.session.get(Product, product_uuid)
    if product_result is None:
        raise NotFoundError(f'Товар {product_id} не найден')

    assert uow.sales is not None
    sale = await uow.sales.create(
        product_id=product_uuid,
        marketplace=marketplace,
        sale_date=sale_date,
        qty=qty,
        unit_price=unit_price,
        external_id=external_id,
    )
    sale.product = product_result

    consumptions = await consume_fifo(product_id, qty, uow)
    await create_sale_lot_consumptions(str(sale.id), consumptions, uow)

    await uow.commit()
    return sale
