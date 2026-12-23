from datetime import UTC, datetime

import pytest
from sqlalchemy import select

from src.models.inventory_lot import InventoryLot
from src.models.sale_lot_consumption import SaleLotConsumption
from src.services.fifo import FifoService
from src.services.purchases import PurchaseService


@pytest.fixture
async def product_with_lots(uow) -> str:
    """Товар с двумя поступлениями (лотами) в разные даты."""
    product = await uow.products.create(name='FIFO Product')
    await PurchaseService(uow).create_purchase(
        product_id=str(product.id),
        purchase_date=datetime(2024, 1, 1, tzinfo=UTC),
        qty=5,
        price=100,
        external_id='fifo-purchase-1',
    )
    await PurchaseService(uow).create_purchase(
        product_id=str(product.id),
        purchase_date=datetime(2024, 1, 2, tzinfo=UTC),
        qty=5,
        price=200,
        external_id='fifo-purchase-2',
    )
    await uow.commit()
    return str(product.id)


async def test_fifo_single_lot(uow) -> None:
    """Списание из одного лота: остаток уменьшается, списание создаётся."""
    product = await uow.products.create(name='Single Lot Product')
    await PurchaseService(uow).create_purchase(
        product_id=str(product.id),
        purchase_date=datetime(2024, 1, 1, tzinfo=UTC),
        qty=10,
        price=100,
        external_id='single-purchase',
    )
    await uow.commit()

    consumptions = await FifoService(uow).consume_fifo(str(product.id), 5)
    assert len(consumptions) == 1
    assert consumptions[0]['qty'] == 5
    assert consumptions[0]['unit_price'] == 100
    assert consumptions[0]['cost'] == 500

    result = await uow.session.execute(
        select(InventoryLot).where(InventoryLot.product_id == product.id),
    )
    lot = result.scalar_one()
    assert lot.qty_remaining == 5


async def test_fifo_multiple_lots(uow, product_with_lots: str) -> None:
    """Списание из нескольких лотов по FIFO: сначала старый, потом новый."""
    consumptions = await FifoService(uow).consume_fifo(product_with_lots, 7)
    assert len(consumptions) == 2
    assert consumptions[0]['qty'] == 5
    assert consumptions[0]['unit_price'] == 100
    assert consumptions[0]['cost'] == 500
    assert consumptions[1]['qty'] == 2
    assert consumptions[1]['unit_price'] == 200
    assert consumptions[1]['cost'] == 400


async def test_fifo_insufficient_stock(uow, product_with_lots: str) -> None:
    """При недостатке остатка consume_fifo бросает ValidationError."""
    from src.core.exceptions import ValidationError

    with pytest.raises(ValidationError):
        await FifoService(uow).consume_fifo(product_with_lots, 11)


async def test_inventory_after_sales(uow, product_with_lots: str) -> None:
    """После продажи qty_remaining уменьшается корректно."""
    await FifoService(uow).consume_fifo(product_with_lots, 7)
    await uow.commit()

    result = await uow.session.execute(
        select(InventoryLot)
        .where(InventoryLot.product_id == product_with_lots)
        .order_by(InventoryLot.purchase_date, InventoryLot.id),
    )
    lots = list(result.scalars().all())
    assert lots[0].qty_remaining == 0
    assert lots[1].qty_remaining == 3


async def test_fifo_exact_stock(uow, product_with_lots: str) -> None:
    """Списание ровно по полному остатку: оба лота опустошаются."""
    consumptions = await FifoService(uow).consume_fifo(product_with_lots, 10)
    assert len(consumptions) == 2
    assert consumptions[0]['qty'] == 5
    assert consumptions[0]['cost'] == 500
    assert consumptions[1]['qty'] == 5
    assert consumptions[1]['cost'] == 1000

    result = await uow.session.execute(
        select(InventoryLot).where(InventoryLot.product_id == product_with_lots),
    )
    lots = list(result.scalars().all())
    assert lots[0].qty_remaining == 0
    assert lots[1].qty_remaining == 0


async def test_fifo_zero_qty(uow, product_with_lots: str) -> None:
    """Списание нулевого количества вызывает ValidationError."""
    from src.core.exceptions import ValidationError

    with pytest.raises(ValidationError):
        await FifoService(uow).consume_fifo(product_with_lots, 0)

    result = await uow.session.execute(
        select(InventoryLot).where(InventoryLot.product_id == product_with_lots),
    )
    lots = list(result.scalars().all())
    assert lots[0].qty_remaining == 5
    assert lots[1].qty_remaining == 5


async def test_fifo_partial_last_lot(uow) -> None:
    """Частичное списание только из последнего лота (старый уже пуст)."""
    product = await uow.products.create(name='Partial Last Lot')
    await PurchaseService(uow).create_purchase(
        product_id=str(product.id),
        purchase_date=datetime(2024, 1, 1, tzinfo=UTC),
        qty=5,
        price=100,
        external_id='partial-old',
    )
    await PurchaseService(uow).create_purchase(
        product_id=str(product.id),
        purchase_date=datetime(2024, 1, 2, tzinfo=UTC),
        qty=5,
        price=200,
        external_id='partial-new',
    )
    await uow.commit()

    # Опустошаем старый лот полностью
    await FifoService(uow).consume_fifo(str(product.id), 5)
    await uow.commit()

    # Списываем 3 из нового лота
    consumptions = await FifoService(uow).consume_fifo(str(product.id), 3)
    assert len(consumptions) == 1
    assert consumptions[0]['qty'] == 3
    assert consumptions[0]['unit_price'] == 200
    assert consumptions[0]['cost'] == 600

    result = await uow.session.execute(
        select(InventoryLot).where(InventoryLot.product_id == product.id).order_by(InventoryLot.purchase_date),
    )
    lots = list(result.scalars().all())
    assert lots[0].qty_remaining == 0
    assert lots[1].qty_remaining == 2


async def test_recalculate_fifo_for_product(uow, product_with_lots: str) -> None:
    """Пересчёт FIFO сбрасывает qty_remaining и удаляет списания."""
    await FifoService(uow).consume_fifo(product_with_lots, 7)
    await uow.commit()

    await FifoService(uow).recalculate_fifo_for_product(product_with_lots)
    await uow.commit()

    result = await uow.session.execute(
        select(InventoryLot).where(InventoryLot.product_id == product_with_lots),
    )
    lots = list(result.scalars().all())
    assert lots[0].qty_remaining == 5
    assert lots[1].qty_remaining == 5

    result = await uow.session.execute(
        select(SaleLotConsumption).join(SaleLotConsumption.sale),
    )
    assert len(list(result.scalars().all())) == 0
