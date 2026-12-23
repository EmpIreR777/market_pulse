from datetime import UTC, datetime
from uuid import uuid4

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.db import async_session_factory, engine
from src.models.base import Base
from src.repositories.expenses import ExpenseRepository
from src.repositories.inventory_lots import InventoryLotRepository
from src.repositories.products import ProductRepository
from src.repositories.purchases import PurchaseRepository
from src.repositories.returns import ReturnRepository
from src.repositories.sale_lot_consumptions import SaleLotConsumptionRepository
from src.repositories.sales import SaleRepository
from src.uow import UnitOfWork


@pytest.fixture
async def async_session() -> AsyncSession:
    """Сессия БД для теста."""
    await engine.dispose()
    session = async_session_factory()
    return session  # noqa: RET504


@pytest.fixture
async def uow(async_session: AsyncSession) -> UnitOfWork:
    """UnitOfWork поверх тестовой сессии."""
    # Очищаем все таблицы перед тестом для изоляции
    for table in reversed(Base.metadata.sorted_tables):
        await async_session.execute(table.delete())
    await async_session.commit()

    uow = UnitOfWork(session_factory=lambda: async_session)
    uow.session = async_session
    uow.purchases = PurchaseRepository(async_session)
    uow.returns = ReturnRepository(async_session)
    uow.sales = SaleRepository(async_session)
    uow.expenses = ExpenseRepository(async_session)
    uow.inventory_lots = InventoryLotRepository(async_session)
    uow.sale_lot_consumptions = SaleLotConsumptionRepository(async_session)
    uow.products = ProductRepository(async_session)
    yield uow
    # Очищаем все таблицы после теста
    await async_session.rollback()
    for table in reversed(Base.metadata.sorted_tables):
        await async_session.execute(table.delete())
    await async_session.commit()


@pytest.fixture
async def test_product(uow: UnitOfWork):
    """Создать тестовый товар."""
    product = await uow.products.create(name='Test Product')
    await uow.commit()
    return product


@pytest.fixture
async def test_purchase(uow, test_product):
    """Создать тестовое поступление с лотом."""
    from src.services.purchases import create_purchase

    purchase = await create_purchase(
        product_id=str(test_product.id),
        purchase_date=datetime(2024, 1, 1, tzinfo=UTC),
        qty=10,
        price=100,
        external_id=f'purchase-{uuid4()}',
        uow=uow,
    )
    return purchase  # noqa: RET504


@pytest.fixture
async def test_sale(uow, test_product):
    """Создать тестовую продажу с FIFO-списанием."""
    from src.services.sales import create_sale

    sale = await create_sale(
        product_id=str(test_product.id),
        marketplace='ozon',
        sale_date=datetime(2024, 1, 2, tzinfo=UTC),
        qty=5,
        unit_price=200,
        external_id=f'sale-{uuid4()}',
        uow=uow,
    )
    return sale  # noqa: RET504
