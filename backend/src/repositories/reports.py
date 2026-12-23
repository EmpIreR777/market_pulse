from datetime import datetime
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm.attributes import InstrumentedAttribute

from src.models.expense import Expense
from src.models.product import Product
from src.models.purchase import Purchase
from src.models.return_ import Return
from src.models.sale import Sale
from src.models.sale_lot_consumption import SaleLotConsumption


class ReportRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_sales_rows(
        self,
        from_date: datetime | None,
        to_date: datetime | None,
    ) -> list[tuple[Any, ...]]:
        costs = (
            select(
                SaleLotConsumption.sale_id,
                func.sum(SaleLotConsumption.cost).label('cost'),
            )
            .group_by(SaleLotConsumption.sale_id)
            .subquery()
        )
        expenses = (
            select(
                Expense.sale_id,
                func.sum(Expense.commission).label('commission'),
                func.sum(Expense.logistics).label('logistics'),
                func.sum(Expense.advertising).label('advertising'),
            )
            .group_by(Expense.sale_id)
            .subquery()
        )
        statement = (
            select(
                Sale.id,
                Sale.sale_date,
                Product.name,
                Sale.marketplace,
                Sale.qty,
                Sale.unit_price,
                Sale.qty * Sale.unit_price,
                func.coalesce(costs.c.cost, 0),
                func.coalesce(expenses.c.commission, 0),
                func.coalesce(expenses.c.logistics, 0),
                func.coalesce(expenses.c.advertising, 0),
                Sale.external_id,
            )
            .join(Product, Product.id == Sale.product_id)
            .outerjoin(costs, costs.c.sale_id == Sale.id)
            .outerjoin(expenses, expenses.c.sale_id == Sale.id)
            .order_by(Sale.sale_date, Sale.id)
        )
        result = await self.session.execute(_filter_date(statement, Sale.sale_date, from_date, to_date))
        return [tuple(row) for row in result.all()]

    async def get_purchase_rows(
        self,
        from_date: datetime | None,
        to_date: datetime | None,
    ) -> list[tuple[Any, ...]]:
        statement = (
            select(
                Purchase.purchase_date,
                Purchase.id,
                Product.name,
                Purchase.qty,
                Purchase.price,
                Purchase.qty * Purchase.price,
                Purchase.external_id,
            )
            .join(Product, Product.id == Purchase.product_id)
            .order_by(Purchase.purchase_date, Purchase.id)
        )
        result = await self.session.execute(_filter_date(statement, Purchase.purchase_date, from_date, to_date))
        return [tuple(row) for row in result.all()]

    async def get_expense_rows(
        self,
        from_date: datetime | None,
        to_date: datetime | None,
    ) -> list[tuple[Any, ...]]:
        statement = (
            select(
                Expense.created_at,
                Expense.id,
                Sale.id,
                Product.name,
                Expense.marketplace,
                Expense.commission,
                Expense.logistics,
                Expense.advertising,
                Expense.commission + Expense.logistics + Expense.advertising,
                Expense.external_id,
            )
            .join(Sale, Sale.id == Expense.sale_id)
            .join(Product, Product.id == Expense.product_id)
            .order_by(Expense.created_at, Expense.id)
        )
        result = await self.session.execute(_filter_date(statement, Expense.created_at, from_date, to_date))
        return [tuple(row) for row in result.all()]

    async def get_return_rows(
        self,
        from_date: datetime | None,
        to_date: datetime | None,
    ) -> list[tuple[Any, ...]]:
        statement = (
            select(
                Return.return_date,
                Return.id,
                Sale.id,
                Product.name,
                Sale.marketplace,
                Return.qty,
                Return.reason,
                Return.external_id,
            )
            .join(Sale, Sale.id == Return.sale_id)
            .join(Product, Product.id == Sale.product_id)
            .order_by(Return.return_date, Return.id)
        )
        result = await self.session.execute(_filter_date(statement, Return.return_date, from_date, to_date))
        return [tuple(row) for row in result.all()]


def _filter_date(
    statement: Any,
    date_column: InstrumentedAttribute[datetime],
    from_date: datetime | None,
    to_date: datetime | None,
) -> Any:
    if from_date is not None:
        statement = statement.where(date_column >= from_date)
    if to_date is not None:
        statement = statement.where(date_column <= to_date)
    return statement
