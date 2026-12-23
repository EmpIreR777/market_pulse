from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.core.db import async_session_factory
from src.repositories.analytics import AnalyticsRepository
from src.repositories.expenses import ExpenseRepository
from src.repositories.inventory_lots import InventoryLotRepository
from src.repositories.products import ProductRepository
from src.repositories.purchases import PurchaseRepository
from src.repositories.reports import ReportRepository
from src.repositories.returns import ReturnRepository
from src.repositories.sale_lot_consumptions import SaleLotConsumptionRepository
from src.repositories.sales import SaleRepository


class UnitOfWork:
    """Unit of Work: одна сессия БД, все репозитории, commit/rollback, контекстный менеджер."""

    def __init__(
        self,
        session_factory: async_sessionmaker[AsyncSession] = async_session_factory,
    ) -> None:
        self.session_factory = session_factory
        self.session: AsyncSession | None = None
        self.purchases: PurchaseRepository | None = None
        self.returns: ReturnRepository | None = None
        self.sales: SaleRepository | None = None
        self.expenses: ExpenseRepository | None = None
        self.inventory_lots: InventoryLotRepository | None = None
        self.sale_lot_consumptions: SaleLotConsumptionRepository | None = None
        self.products: ProductRepository | None = None
        self.analytics: AnalyticsRepository | None = None
        self.reports: ReportRepository | None = None

    async def __aenter__(self) -> UnitOfWork:
        self.session = self.session_factory()
        self.purchases = PurchaseRepository(self.session)
        self.returns = ReturnRepository(self.session)
        self.sales = SaleRepository(self.session)
        self.expenses = ExpenseRepository(self.session)
        self.inventory_lots = InventoryLotRepository(self.session)
        self.sale_lot_consumptions = SaleLotConsumptionRepository(self.session)
        self.products = ProductRepository(self.session)
        self.analytics = AnalyticsRepository(self.session)
        self.reports = ReportRepository(self.session)
        return self

    async def __aexit__(self, exc_type: object, exc_val: object, exc_tb: object) -> None:
        if exc_type is not None:
            await self.rollback()
        if self.session is not None:
            await self.session.close()

    async def commit(self) -> None:
        assert self.session is not None
        await self.session.commit()

    async def rollback(self) -> None:
        assert self.session is not None
        await self.session.rollback()
