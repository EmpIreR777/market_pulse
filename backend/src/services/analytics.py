from datetime import datetime
from typing import Any

from sqlalchemy import func, select

from src.models.expense import Expense
from src.models.inventory_lot import InventoryLot
from src.models.product import Product
from src.models.sale import Sale
from src.models.sale_lot_consumption import SaleLotConsumption
from src.uow import UnitOfWork


async def get_summary(
    from_date: datetime | None,
    to_date: datetime | None,
    uow: UnitOfWork,
) -> dict[str, Any]:
    """Общая аналитика: выручка, себестоимость, расходы, прибыль, маржинальность."""
    assert uow.session is not None
    stmt = select(
        func.coalesce(func.sum(Sale.qty * Sale.unit_price), 0).label('revenue'),
    ).select_from(Sale)

    if from_date is not None:
        stmt = stmt.where(Sale.sale_date >= from_date)
    if to_date is not None:
        stmt = stmt.where(Sale.sale_date <= to_date)

    revenue_result = await uow.session.execute(stmt)
    revenue = revenue_result.scalar_one() or 0

    cost_stmt = select(func.coalesce(func.sum(SaleLotConsumption.cost), 0)).join(
        Sale, SaleLotConsumption.sale_id == Sale.id
    )
    if from_date is not None:
        cost_stmt = cost_stmt.where(Sale.sale_date >= from_date)
    if to_date is not None:
        cost_stmt = cost_stmt.where(Sale.sale_date <= to_date)

    cost_result = await uow.session.execute(cost_stmt)
    cost = cost_result.scalar_one() or 0

    exp_stmt = select(
        func.coalesce(
            func.sum(Expense.commission + Expense.logistics + Expense.advertising),
            0,
        ),
    )
    if from_date is not None:
        exp_stmt = exp_stmt.where(Expense.created_at >= from_date)
    if to_date is not None:
        exp_stmt = exp_stmt.where(Expense.created_at <= to_date)

    exp_result = await uow.session.execute(exp_stmt)
    expenses = exp_result.scalar_one() or 0

    profit = revenue - cost - expenses
    margin = (profit / revenue * 100) if revenue > 0 else 0.0

    return {
        'revenue': revenue,
        'cost': cost,
        'expenses': expenses,
        'profit': profit,
        'margin': round(margin, 2),
    }


async def get_product_analytics(
    from_date: datetime | None,
    to_date: datetime | None,
    uow: UnitOfWork,
) -> list[dict[str, Any]]:
    """Аналитика по товарам: выручка, себестоимость, расходы, прибыль, маржинальность."""
    items, _ = await _get_grouped_analytics(
        Sale.product_id, from_date, to_date, uow, None, None, include_product_name=True
    )
    return items


async def get_marketplace_analytics(
    from_date: datetime | None,
    to_date: datetime | None,
    uow: UnitOfWork,
) -> list[dict[str, Any]]:
    """Аналитика по маркетплейсам: выручка, себестоимость, расходы, прибыль, маржинальность."""
    items, _ = await _get_grouped_analytics(
        Sale.marketplace, from_date, to_date, uow, None, None
    )
    return items


async def get_product_analytics_page(
    from_date: datetime | None,
    to_date: datetime | None,
    page: int,
    page_size: int,
    uow: UnitOfWork,
) -> dict[str, Any]:
    items, total = await _get_grouped_analytics(
        Sale.product_id, from_date, to_date, uow, page, page_size, include_product_name=True
    )
    return {'items': items, 'total': total, 'page': page, 'page_size': page_size}


async def _get_grouped_analytics(
    group_column: Any,
    from_date: datetime | None,
    to_date: datetime | None,
    uow: UnitOfWork,
    page: int | None,
    page_size: int | None,
    include_product_name: bool = False,
) -> tuple[list[dict[str, Any]], int]:
    assert uow.session is not None
    sale_costs = (
        select(
            SaleLotConsumption.sale_id,
            func.sum(SaleLotConsumption.cost).label('cost'),
        )
        .group_by(SaleLotConsumption.sale_id)
        .subquery()
    )
    selected_columns = [group_column]
    if include_product_name:
        selected_columns.append(Product.name.label('product_name'))
    stmt = (
        select(
            *selected_columns,
            func.coalesce(func.sum(Sale.qty * Sale.unit_price), 0).label('revenue'),
            func.coalesce(func.sum(sale_costs.c.cost), 0).label('cost'),
        )
        .select_from(Sale)
        .outerjoin(sale_costs, sale_costs.c.sale_id == Sale.id)
        .group_by(group_column)
    )
    if include_product_name:
        stmt = stmt.join(Product, Product.id == Sale.product_id).group_by(Product.name)
    if from_date is not None:
        stmt = stmt.where(Sale.sale_date >= from_date)
    if to_date is not None:
        stmt = stmt.where(Sale.sale_date <= to_date)

    total_result = await uow.session.execute(
        select(func.count()).select_from(stmt.subquery())
    )
    total = total_result.scalar_one()

    stmt = stmt.order_by(group_column)
    if page is not None and page_size is not None:
        stmt = stmt.offset((page - 1) * page_size).limit(page_size)
    result = await uow.session.execute(stmt)

    items: list[dict[str, Any]] = []
    for row in result.all():
        group_value = row[0]
        product_name, revenue, cost = row[1:] if include_product_name else (None, *row[1:])
        profit = revenue - cost
        margin = (profit / revenue * 100) if revenue > 0 else 0.0
        key = 'product_id' if group_column is Sale.product_id else 'marketplace'
        item = {
            key: str(group_value) if key == 'product_id' else group_value,
            'revenue': revenue,
            'cost': cost,
            'profit': profit,
            'margin': round(margin, 2),
        }
        if include_product_name:
            item['product_name'] = product_name
        items.append(item)
    return items, total


async def get_inventory(uow: UnitOfWork) -> list[dict[str, Any]]:
    """Остатки товара и стоимость остатков по лотам."""
    assert uow.session is not None
    stmt = select(
        InventoryLot.product_id,
        Product.name.label('product_name'),
        func.coalesce(func.sum(InventoryLot.qty_remaining), 0).label('qty_remaining'),
        func.coalesce(func.sum(InventoryLot.qty_remaining * InventoryLot.unit_price), 0).label('cost'),
    ).join(Product, Product.id == InventoryLot.product_id).group_by(
        InventoryLot.product_id, Product.name
    )

    result = await uow.session.execute(stmt)
    rows = result.all()

    items: list[dict[str, Any]] = []
    for product_id, product_name, qty_remaining, cost in rows:
        items.append(
            {
                'product_id': str(product_id),
                'product_name': product_name,
                'qty_remaining': qty_remaining,
                'cost': cost,
            }
        )
    return items


async def get_detail(
    product_id: str,
    from_date: datetime | None,
    to_date: datetime | None,
    uow: UnitOfWork,
) -> list[dict[str, Any]]:
    """Детализация по товару: продажи → лоты → расходы → прибыль."""
    assert uow.session is not None
    stmt = (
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
        stmt = stmt.where(Sale.sale_date >= from_date)
    if to_date is not None:
        stmt = stmt.where(Sale.sale_date <= to_date)

    stmt = stmt.group_by(Sale.id, Sale.sale_date, Sale.qty, Sale.unit_price)

    result = await uow.session.execute(stmt)
    rows = result.all()

    items: list[dict[str, Any]] = []
    for sale_id, sale_date, qty, unit_price, cost in rows:
        revenue = qty * unit_price
        profit = revenue - cost
        items.append(
            {
                'sale_id': str(sale_id),
                'sale_date': sale_date.isoformat() if sale_date else None,
                'qty': qty,
                'unit_price': unit_price,
                'revenue': revenue,
                'cost': cost,
                'profit': profit,
            }
        )
    return items
