from datetime import datetime
from io import BytesIO
from typing import Any, Sequence

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.worksheet import Worksheet
from sqlalchemy import func, select
from sqlalchemy.sql import ColumnElement, Select

from src.models.expense import Expense
from src.models.inventory_lot import InventoryLot
from src.models.product import Product
from src.models.purchase import Purchase
from src.models.return_ import Return
from src.models.sale import Sale
from src.models.sale_lot_consumption import SaleLotConsumption
from src.services.analytics import (
    get_inventory,
    get_marketplace_analytics,
    get_product_analytics,
    get_summary,
)
from src.uow import UnitOfWork

XLSX_MIME_TYPE = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'


async def build_excel_report(
    from_date: datetime | None,
    to_date: datetime | None,
    uow: UnitOfWork,
) -> bytes:
    assert uow.session is not None
    workbook = Workbook()
    workbook.remove(workbook.active)

    summary = await get_summary(from_date, to_date, uow)
    products = await get_product_analytics(from_date, to_date, uow)
    marketplaces = await get_marketplace_analytics(from_date, to_date, uow)
    inventory = await get_inventory(uow)
    _add_summary_sheet(workbook, summary, inventory, from_date, to_date)
    _add_sheet(
        workbook,
        'По товарам',
        ['Товар', 'ID товара', 'Выручка, ₽', 'Себестоимость, ₽', 'Прибыль, ₽', 'Маржинальность, %'],
        [
            (
                item['product_name'],
                item['product_id'],
                item['revenue'],
                item['cost'],
                item['profit'],
                item['margin'],
            )
            for item in products
        ],
        currency_columns={3, 4, 5},
        percentage_columns={6},
    )
    _add_sheet(
        workbook,
        'По площадкам',
        ['Площадка', 'Выручка, ₽', 'Себестоимость, ₽', 'Прибыль, ₽', 'Маржинальность, %'],
        [
            (item['marketplace'], item['revenue'], item['cost'], item['profit'], item['margin'])
            for item in marketplaces
        ],
        currency_columns={2, 3, 4},
        percentage_columns={5},
    )
    await _add_sales_sheet(workbook, from_date, to_date, uow)
    await _add_purchases_sheet(workbook, from_date, to_date, uow)
    await _add_expenses_sheet(workbook, from_date, to_date, uow)
    await _add_returns_sheet(workbook, from_date, to_date, uow)
    await _add_inventory_sheets(workbook, inventory, uow)

    output = BytesIO()
    workbook.save(output)
    return output.getvalue()


def _add_summary_sheet(
    workbook: Workbook,
    summary: dict[str, int | float],
    inventory: list[dict[str, object]],
    from_date: datetime | None,
    to_date: datetime | None,
) -> None:
    inventory_cost = sum(int(item['cost']) for item in inventory)
    inventory_qty = sum(int(item['qty_remaining']) for item in inventory)
    rows: list[Sequence[object]] = [
        ('Период', _period_text(from_date, to_date), 'Период фильтрует продажи и связанные финансовые операции'),
        ('Выручка', summary['revenue'], 'Сумма продаж за выбранный период'),
        ('Себестоимость', summary['cost'], 'FIFO-себестоимость проданных лотов'),
        ('Расходы', summary['expenses'], 'Комиссия, логистика и реклама за период'),
        ('Прибыль', summary['profit'], 'Выручка − себестоимость − расходы'),
        ('Маржинальность', summary['margin'], 'Прибыль ÷ выручка × 100'),
        ('Количество товаров в остатках', inventory_qty, 'Текущий остаток, без ограничения периодом'),
        ('Стоимость остатков', inventory_cost, 'Текущая стоимость оставшихся лотов'),
    ]
    _add_sheet(
        workbook,
        'Сводка',
        ['Показатель', 'Значение', 'Пояснение'],
        rows,
        currency_rows={3, 4, 5, 6, 9},
        percentage_rows={7},
    )


async def _add_sales_sheet(
    workbook: Workbook,
    from_date: datetime | None,
    to_date: datetime | None,
    uow: UnitOfWork,
) -> None:
    assert uow.session is not None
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
    stmt = (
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
    stmt = _filter_date(stmt, Sale.sale_date, from_date, to_date)
    result = await uow.session.execute(stmt)
    rows = []
    for row in result.all():
        sale_id, sale_date, product_name, marketplace, qty, unit_price, revenue, cost, commission, logistics, advertising, external_id = row
        rows.append(
            (
                _excel_datetime(sale_date),
                str(sale_id),
                product_name,
                marketplace,
                qty,
                unit_price,
                revenue,
                cost,
                commission,
                logistics,
                advertising,
                revenue - cost - commission - logistics - advertising,
                external_id,
            )
        )
    _add_sheet(
        workbook,
        'Продажи',
        [
            'Дата',
            'ID продажи',
            'Товар',
            'Площадка',
            'Количество',
            'Цена за шт., ₽',
            'Выручка, ₽',
            'Себестоимость, ₽',
            'Комиссия, ₽',
            'Логистика, ₽',
            'Реклама, ₽',
            'Прибыль, ₽',
            'Внешний ID',
        ],
        rows,
        currency_columns={6, 7, 8, 9, 10, 11, 12},
        date_columns={1},
    )


async def _add_purchases_sheet(
    workbook: Workbook,
    from_date: datetime | None,
    to_date: datetime | None,
    uow: UnitOfWork,
) -> None:
    assert uow.session is not None
    stmt = (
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
    stmt = _filter_date(stmt, Purchase.purchase_date, from_date, to_date)
    result = await uow.session.execute(stmt)
    _add_sheet(
        workbook,
        'Закупки',
        ['Дата', 'ID закупки', 'Товар', 'Количество', 'Цена за шт., ₽', 'Сумма, ₽', 'Внешний ID'],
        [
            (_excel_datetime(row[0]), str(row[1]), *row[2:])
            for row in result.all()
        ],
        currency_columns={5, 6},
        date_columns={1},
    )


async def _add_expenses_sheet(
    workbook: Workbook,
    from_date: datetime | None,
    to_date: datetime | None,
    uow: UnitOfWork,
) -> None:
    assert uow.session is not None
    stmt = (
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
    stmt = _filter_date(stmt, Expense.created_at, from_date, to_date)
    result = await uow.session.execute(stmt)
    _add_sheet(
        workbook,
        'Расходы',
        [
            'Дата',
            'ID расхода',
            'ID продажи',
            'Товар',
            'Площадка',
            'Комиссия, ₽',
            'Логистика, ₽',
            'Реклама, ₽',
            'Всего, ₽',
            'Внешний ID',
        ],
        [
            (_excel_datetime(row[0]), str(row[1]), str(row[2]), *row[3:])
            for row in result.all()
        ],
        currency_columns={6, 7, 8, 9},
        date_columns={1},
    )


async def _add_returns_sheet(
    workbook: Workbook,
    from_date: datetime | None,
    to_date: datetime | None,
    uow: UnitOfWork,
) -> None:
    assert uow.session is not None
    stmt = (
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
    stmt = _filter_date(stmt, Return.return_date, from_date, to_date)
    result = await uow.session.execute(stmt)
    _add_sheet(
        workbook,
        'Возвраты',
        ['Дата', 'ID возврата', 'ID продажи', 'Товар', 'Площадка', 'Количество', 'Причина', 'Внешний ID'],
        [
            (_excel_datetime(row[0]), str(row[1]), str(row[2]), *row[3:])
            for row in result.all()
        ],
        date_columns={1},
    )


async def _add_inventory_sheets(
    workbook: Workbook,
    inventory: list[dict[str, object]],
    uow: UnitOfWork,
) -> None:
    assert uow.session is not None
    _add_sheet(
        workbook,
        'Остатки по товарам',
        ['Товар', 'ID товара', 'Количество в остатке', 'Стоимость, ₽'],
        [
            (item['product_name'], item['product_id'], item['qty_remaining'], item['cost'])
            for item in inventory
        ],
        currency_columns={4},
    )
    stmt = (
        select(
            Product.name,
            InventoryLot.product_id,
            InventoryLot.purchase_date,
            InventoryLot.id,
            InventoryLot.qty_initial,
            InventoryLot.qty_remaining,
            InventoryLot.unit_price,
            InventoryLot.qty_remaining * InventoryLot.unit_price,
        )
        .join(Product, Product.id == InventoryLot.product_id)
        .where(InventoryLot.qty_remaining > 0)
        .order_by(Product.name, InventoryLot.purchase_date, InventoryLot.id)
    )
    result = await uow.session.execute(stmt)
    _add_sheet(
        workbook,
        'Остатки по лотам',
        [
            'Товар',
            'ID товара',
            'Дата закупки',
            'ID лота',
            'Начальное количество',
            'Остаток',
            'Цена закупки, ₽',
            'Стоимость остатка, ₽',
        ],
        [
            (row[0], str(row[1]), _excel_datetime(row[2]), str(row[3]), *row[4:])
            for row in result.all()
        ],
        currency_columns={7, 8},
        date_columns={3},
    )


def _filter_date(
    statement: Select[Any],
    date_column: ColumnElement[datetime],
    from_date: datetime | None,
    to_date: datetime | None,
) -> Select[Any]:
    if from_date is not None:
        statement = statement.where(date_column >= from_date)
    if to_date is not None:
        statement = statement.where(date_column <= to_date)
    return statement


def _add_sheet(
    workbook: Workbook,
    title: str,
    headers: list[str],
    rows: Sequence[Sequence[object]],
    currency_columns: set[int] | None = None,
    percentage_columns: set[int] | None = None,
    percentage_rows: set[int] | None = None,
    date_columns: set[int] | None = None,
    currency_rows: set[int] | None = None,
) -> Worksheet:
    worksheet = workbook.create_sheet(title)
    worksheet.append(headers)
    for row in rows:
        worksheet.append(list(row))

    header_fill = PatternFill('solid', fgColor='17130E')
    for cell in worksheet[1]:
        cell.fill = header_fill
        cell.font = Font(color='FFF9EE', bold=True)
        cell.alignment = Alignment(vertical='center', wrap_text=True)
    worksheet.row_dimensions[1].height = 30
    worksheet.freeze_panes = 'A2'
    worksheet.auto_filter.ref = worksheet.dimensions

    for column in currency_columns or set():
        for cell in worksheet.iter_cols(min_col=column, max_col=column, min_row=2):
            for value in cell:
                value.number_format = '#,##0.00 "₽"'
    for column in percentage_columns or set():
        for cell in worksheet.iter_cols(min_col=column, max_col=column, min_row=2):
            for value in cell:
                value.number_format = '0.00"%"'
    for row in percentage_rows or set():
        worksheet.cell(row=row, column=2).number_format = '0.00"%"'
    for row in currency_rows or set():
        worksheet.cell(row=row, column=2).number_format = '#,##0.00 "₽"'
    for column in date_columns or set():
        for cell in worksheet.iter_cols(min_col=column, max_col=column, min_row=2):
            for value in cell:
                value.number_format = 'dd.mm.yyyy hh:mm'

    for cells in worksheet.columns:
        column_letter = cells[0].column_letter
        max_width = max((len(str(cell.value or '')) for cell in cells), default=0)
        worksheet.column_dimensions[column_letter].width = min(max(max_width + 2, 12), 42)
    return worksheet


def _period_text(from_date: datetime | None, to_date: datetime | None) -> str:
    start = from_date.date().isoformat() if from_date is not None else 'начало'
    end = to_date.date().isoformat() if to_date is not None else 'текущая дата'
    return f'{start} — {end}'


def _excel_datetime(value: datetime) -> datetime:
    return value.replace(tzinfo=None)
