from datetime import UTC, datetime

import pytest
from sqlalchemy import select

from src.core.exceptions import AlreadyExistsError, NotFoundError
from src.models.inventory_lot import InventoryLot
from src.services.purchases import create_purchase


async def test_create_purchase_success(uow) -> None:
    """Успешное создание поступления: Purchase + InventoryLot."""
    product = await uow.products.create(name='Purchase Product')
    purchase = await create_purchase(
        product_id=str(product.id),
        purchase_date=datetime(2024, 1, 1, tzinfo=UTC),
        qty=10,
        price=100,
        external_id='ext-purchase-1',
        uow=uow,
    )

    assert purchase.external_id == 'ext-purchase-1'
    assert purchase.qty == 10
    assert purchase.price == 100

    result = await uow.session.execute(
        select(InventoryLot).where(InventoryLot.product_id == product.id),
    )
    lot = result.scalar_one()
    assert lot.qty_initial == 10
    assert lot.qty_remaining == 10
    assert lot.unit_price == 100


async def test_create_purchase_duplicate_external_id(uow) -> None:
    """Повторный external_id вызывает AlreadyExistsError."""
    product = await uow.products.create(name='Dup Product')
    await create_purchase(
        product_id=str(product.id),
        purchase_date=datetime(2024, 1, 1, tzinfo=UTC),
        qty=10,
        price=100,
        external_id='ext-dup',
        uow=uow,
    )
    await uow.commit()

    with pytest.raises(AlreadyExistsError):
        await create_purchase(
            product_id=str(product.id),
            purchase_date=datetime(2024, 1, 2, tzinfo=UTC),
            qty=5,
            price=200,
            external_id='ext-dup',
            uow=uow,
        )


async def test_create_purchase_product_not_found(uow) -> None:
    """Несуществующий продукт вызывает NotFoundError."""
    with pytest.raises(NotFoundError):
        await create_purchase(
            product_id='00000000-0000-0000-0000-000000000000',
            purchase_date=datetime(2024, 1, 1, tzinfo=UTC),
            qty=10,
            price=100,
            external_id='ext-missing-product',
            uow=uow,
        )
