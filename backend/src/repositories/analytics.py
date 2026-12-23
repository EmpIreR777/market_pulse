from datetime import datetime
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm.attributes import InstrumentedAttribute

from src.models.expense import Expense
from src.models.product import Product
from src.models.sale import Sale
from src.models.sale_lot_consumption import SaleLotConsumption


class AnalyticsRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_summary_totals(
        self,
        from_date: datetime | None,
        to_date: datetime | None,
    ) -> tuple[int, int, int]:
        revenue_stmt = select(func.coalesce(func.sum(Sale.qty * Sale.unit_price), 0)).select_from(Sale)
        cost_stmt = select(func.coalesce(func.sum(SaleLotConsumption.cost), 0)).join(
            Sale, SaleLotConsumption.sale_id == Sale.id
        )
        expenses_stmt = (
            select(
                func.coalesce(
                    func.sum(Expense.commission + Expense.logistics + Expense.advertising),
                    0,
                )
            )
            .select_from(Expense)
            .join(Sale, Expense.sale_id == Sale.id)
        )
        if from_date is not None:
            revenue_stmt = revenue_stmt.where(Sale.sale_date >= from_date)
            cost_stmt = cost_stmt.where(Sale.sale_date >= from_date)
            expenses_stmt = expenses_stmt.where(Sale.sale_date >= from_date)
        if to_date is not None:
            revenue_stmt = revenue_stmt.where(Sale.sale_date <= to_date)
            cost_stmt = cost_stmt.where(Sale.sale_date <= to_date)
            expenses_stmt = expenses_stmt.where(Sale.sale_date <= to_date)

        revenue = (await self.session.execute(revenue_stmt)).scalar_one()
        cost = (await self.session.execute(cost_stmt)).scalar_one()
        expenses = (await self.session.execute(expenses_stmt)).scalar_one()
        return revenue, cost, expenses

    async def get_grouped_products(
        self,
        from_date: datetime | None,
        to_date: datetime | None,
        page: int | None = None,
        page_size: int | None = None,
    ) -> tuple[list[tuple[Any, ...]], int]:
        return await self._get_grouped_sales(
            Sale.product_id,
            from_date,
            to_date,
            page,
            page_size,
            include_product_name=True,
        )

    async def get_grouped_marketplaces(
        self,
        from_date: datetime | None,
        to_date: datetime | None,
    ) -> tuple[list[tuple[Any, ...]], int]:
        return await self._get_grouped_sales(
            Sale.marketplace,
            from_date,
            to_date,
            None,
            None,
        )

    async def _get_grouped_sales(
        self,
        group_column: InstrumentedAttribute[Any],
        from_date: datetime | None,
        to_date: datetime | None,
        page: int | None,
        page_size: int | None,
        include_product_name: bool = False,
    ) -> tuple[list[tuple[Any, ...]], int]:
        sale_costs = (
            select(
                SaleLotConsumption.sale_id,
                func.sum(SaleLotConsumption.cost).label('cost'),
            )
            .group_by(SaleLotConsumption.sale_id)
            .subquery()
        )
        sale_expenses = (
            select(
                Expense.sale_id,
                func.sum(Expense.commission + Expense.logistics + Expense.advertising).label('expenses'),
            )
            .group_by(Expense.sale_id)
            .subquery()
        )
        selected_columns: list[Any] = [group_column]
        if include_product_name:
            selected_columns.append(Product.name.label('product_name'))
        statement = (
            select(
                *selected_columns,
                func.coalesce(func.sum(Sale.qty * Sale.unit_price), 0).label('revenue'),
                func.coalesce(func.sum(sale_costs.c.cost), 0).label('cost'),
                func.coalesce(func.sum(sale_expenses.c.expenses), 0).label('expenses'),
            )
            .select_from(Sale)
            .outerjoin(sale_costs, sale_costs.c.sale_id == Sale.id)
            .outerjoin(sale_expenses, sale_expenses.c.sale_id == Sale.id)
            .group_by(group_column)
        )
        if include_product_name:
            statement = statement.join(Product, Product.id == Sale.product_id).group_by(Product.name)
        if from_date is not None:
            statement = statement.where(Sale.sale_date >= from_date)
        if to_date is not None:
            statement = statement.where(Sale.sale_date <= to_date)

        count_result = await self.session.execute(select(func.count()).select_from(statement.subquery()))
        total = count_result.scalar_one()

        statement = statement.order_by(group_column)
        if page is not None and page_size is not None:
            statement = statement.offset((page - 1) * page_size).limit(page_size)
        result = await self.session.execute(statement)
        return [tuple(row) for row in result.all()], total

    async def get_product_sales_detail(
        self,
        product_id: str,
        from_date: datetime | None,
        to_date: datetime | None,
    ) -> list[tuple[Any, ...]]:
        statement = (
            select(
                Sale.id,
                Sale.sale_date,
                Sale.qty,
                Sale.unit_price,
                func.coalesce(func.sum(SaleLotConsumption.cost), 0).label('cost'),
            )
            .select_from(Sale)
            .outerjoin(SaleLotConsumption, SaleLotConsumption.sale_id == Sale.id)
            .where(Sale.product_id == product_id)
        )
        if from_date is not None:
            statement = statement.where(Sale.sale_date >= from_date)
        if to_date is not None:
            statement = statement.where(Sale.sale_date <= to_date)
        statement = statement.group_by(Sale.id, Sale.sale_date, Sale.qty, Sale.unit_price)

        result = await self.session.execute(statement)
        return [tuple(row) for row in result.all()]
