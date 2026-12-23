from collections.abc import AsyncGenerator

from fastapi import Depends

from src.services.analytics import AnalyticsService
from src.services.purchases import PurchaseService
from src.services.reports import ReportService
from src.services.sales import SalesService
from src.uow import UnitOfWork


async def get_uow_dep() -> AsyncGenerator[UnitOfWork]:
    """DI-провайдер UnitOfWork: одна сессия на HTTP-запрос."""
    async with UnitOfWork() as uow:
        yield uow


def get_analytics_service(uow: UnitOfWork = Depends(get_uow_dep)) -> AnalyticsService:
    return AnalyticsService(uow)


def get_purchase_service(uow: UnitOfWork = Depends(get_uow_dep)) -> PurchaseService:
    return PurchaseService(uow)


def get_report_service(uow: UnitOfWork = Depends(get_uow_dep)) -> ReportService:
    return ReportService(uow)


def get_sales_service(uow: UnitOfWork = Depends(get_uow_dep)) -> SalesService:
    return SalesService(uow)
