from typing import Any
from uuid import UUID

from src.core.exceptions import ValidationError
from src.models.sale_lot_consumption import SaleLotConsumption
from src.uow import UnitOfWork


async def consume_fifo(
    product_id: str,
    qty: int,
    uow: UnitOfWork,
) -> list[dict[str, Any]]:
    """Списать qty товара по FIFO: лоты по purchase_date, id.

    Обновляет qty_remaining на лотах. Возвращает список
    {lot_id, qty, unit_price, cost} для создания SaleLotConsumption.
    """
    if qty <= 0:
        raise ValidationError('Количество для списания должно быть положительным')

    assert uow.inventory_lots is not None
    lots = await uow.inventory_lots.get_available_for_product(UUID(product_id))

    remaining = qty
    consumptions: list[dict[str, Any]] = []

    for lot in lots:
        if remaining <= 0:
            break
        take = min(remaining, lot.qty_remaining)
        cost = take * lot.unit_price
        lot.qty_remaining -= take
        remaining -= take

        consumptions.append(
            {
                'lot_id': lot.id,
                'qty': take,
                'unit_price': lot.unit_price,
                'cost': cost,
            },
        )

    if remaining > 0:
        raise ValidationError(
            f'Недостаточно остатка товара {product_id}: нужно {qty}, доступно {qty - remaining}',
        )

    return consumptions


async def create_sale_lot_consumptions(
    sale_id: str,
    consumptions: list[dict[str, Any]],
    uow: UnitOfWork,
) -> list[SaleLotConsumption]:
    """Создать записи SaleLotConsumption для продажи после FIFO-списания."""
    created: list[SaleLotConsumption] = []
    assert uow.session is not None
    for item in consumptions:
        consumption = SaleLotConsumption(
            sale_id=sale_id,
            lot_id=item['lot_id'],
            qty=item['qty'],
            unit_price=item['unit_price'],
            cost=item['cost'],
        )
        uow.session.add(consumption)
        created.append(consumption)
    return created


async def recalculate_fifo_for_product(product_id: str, uow: UnitOfWork) -> None:
    """Пересчитать FIFO для товара с нуля: сбросить qty_remaining и удалить списания."""
    assert uow.sale_lot_consumptions is not None
    await uow.sale_lot_consumptions.delete_for_product(UUID(product_id))

    assert uow.inventory_lots is not None
    await uow.inventory_lots.reset_qty_remaining_for_product(UUID(product_id))
