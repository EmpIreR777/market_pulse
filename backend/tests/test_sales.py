from datetime import UTC, datetime

import pytest
from sqlalchemy import select

from src.core.exceptions import AlreadyExistsError, NotFoundError, ValidationError
from src.models.sale_lot_consumption import SaleLotConsumption
from src.services.purchases import PurchaseService
from src.services.sales import SalesService


async def test_create_sale_with_fifo(uow) -> None:
    """Успешная продажа: Sale + FIFO-списание + SaleLotConsumption."""
    product = await uow.products.create(name='Sale Product')
    purchase = await PurchaseService(uow).create_purchase(
        product_id=str(product.id),
        purchase_date=datetime(2024, 1, 1, tzinfo=UTC),
        qty=10,
        price=100,
        external_id='ext-purchase-sale-1',
    )
    await uow.inventory_lots.create(
        product_id=product.id,
        purchase_id=purchase.id,
        qty_initial=10,
        qty_remaining=10,
        unit_price=100,
        purchase_date=datetime(2024, 1, 1, tzinfo=UTC),
    )
    await uow.commit()

    sale = await SalesService(uow).create_sale(
        product_id=str(product.id),
        marketplace='ozon',
        sale_date=datetime(2024, 1, 2, tzinfo=UTC),
        qty=5,
        unit_price=200,
        external_id='ext-sale-1',
    )

    assert sale.qty == 5
    assert sale.unit_price == 200

    result = await uow.session.execute(
        select(SaleLotConsumption).where(SaleLotConsumption.sale_id == sale.id),
    )
    consumptions = list(result.scalars().all())
    assert len(consumptions) == 1
    assert consumptions[0].qty == 5
    assert consumptions[0].unit_price == 100
    assert consumptions[0].cost == 500


async def test_create_sale_duplicate_external_id(uow) -> None:
    """Повторный external_id вызывает AlreadyExistsError."""
    product = await uow.products.create(name='Dup Sale Product')
    purchase = await PurchaseService(uow).create_purchase(
        product_id=str(product.id),
        purchase_date=datetime(2024, 1, 1, tzinfo=UTC),
        qty=10,
        price=100,
        external_id='ext-purchase-dup-sale',
    )
    await uow.inventory_lots.create(
        product_id=product.id,
        purchase_id=purchase.id,
        qty_initial=10,
        qty_remaining=10,
        unit_price=100,
        purchase_date=datetime(2024, 1, 1, tzinfo=UTC),
    )
    await SalesService(uow).create_sale(
        product_id=str(product.id),
        marketplace='ozon',
        sale_date=datetime(2024, 1, 2, tzinfo=UTC),
        qty=5,
        unit_price=200,
        external_id='ext-sale-dup',
    )
    await uow.commit()

    with pytest.raises(AlreadyExistsError):
        await SalesService(uow).create_sale(
            product_id=str(product.id),
            marketplace='wb',
            sale_date=datetime(2024, 1, 3, tzinfo=UTC),
            qty=3,
            unit_price=300,
            external_id='ext-sale-dup',
        )


async def test_create_sale_insufficient_stock(uow) -> None:
    """Недостаток остатка вызывает ValidationError."""
    product = await uow.products.create(name='No Stock Product')
    await PurchaseService(uow).create_purchase(
        product_id=str(product.id),
        purchase_date=datetime(2024, 1, 1, tzinfo=UTC),
        qty=3,
        price=100,
        external_id='ext-purchase-no-stock',
    )
    await uow.commit()

    with pytest.raises(ValidationError):
        await SalesService(uow).create_sale(
            product_id=str(product.id),
            marketplace='ozon',
            sale_date=datetime(2024, 1, 2, tzinfo=UTC),
            qty=5,
            unit_price=200,
            external_id='ext-sale-no-stock',
        )


async def test_create_sale_product_not_found(uow) -> None:
    """Несуществующий продукт вызывает NotFoundError."""
    with pytest.raises(NotFoundError):
        await SalesService(uow).create_sale(
            product_id='00000000-0000-0000-0000-000000000000',
            marketplace='ozon',
            sale_date=datetime(2024, 1, 2, tzinfo=UTC),
            qty=5,
            unit_price=200,
            external_id='ext-sale-missing-product',
        )
