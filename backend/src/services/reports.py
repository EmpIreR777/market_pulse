from collections.abc import Sequence
from datetime import datetime
from io import BytesIO
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

from src.services.analytics import AnalyticsService
from src.uow import UnitOfWork

XLSX_MIME_TYPE = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'


class ReportService:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow
        self.analytics = AnalyticsService(uow)

    async def build_excel_report(self, from_date: datetime | None, to_date: datetime | None) -> bytes:
        assert self.uow.reports is not None
        workbook = Workbook()
        workbook.remove(workbook.worksheets[0])

        sales_rows = await self.uow.reports.get_sales_rows(from_date, to_date)
        purchase_rows = await self.uow.reports.get_purchase_rows(from_date, to_date)
        expense_rows = await self.uow.reports.get_expense_rows(from_date, to_date)
        return_rows = await self.uow.reports.get_return_rows(from_date, to_date)
        summary = await self.analytics.get_summary(from_date, to_date)
        products = await self.analytics.get_product_analytics(from_date, to_date)
        marketplaces = await self.analytics.get_marketplace_analytics(from_date, to_date)
        inventory = await self.analytics.get_inventory(to_date)
        inventory_lots = await self.analytics.get_inventory_lots(to_date)

        self._add_summary_sheet(workbook, summary, inventory, from_date, to_date)
        self._add_sheet(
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
        self._add_sheet(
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
        self._add_sales_sheet(workbook, sales_rows)
        self._add_purchases_sheet(workbook, purchase_rows)
        self._add_expenses_sheet(workbook, expense_rows)
        self._add_returns_sheet(workbook, return_rows)
        self._add_inventory_sheets(workbook, inventory, inventory_lots)

        output = BytesIO()
        workbook.save(output)
        return output.getvalue()

    def _add_summary_sheet(
        self,
        workbook: Workbook,
        summary: dict[str, int | float],
        inventory: list[dict[str, Any]],
        from_date: datetime | None,
        to_date: datetime | None,
    ) -> None:
        inventory_cost = sum(int(item['cost']) for item in inventory)
        inventory_qty = sum(int(item['qty_remaining']) for item in inventory)
        rows: list[Sequence[object]] = [
            (
                'Период',
                self._period_text(from_date, to_date),
                'Период фильтрует продажи и связанные финансовые операции',
            ),
            ('Выручка', summary['revenue'], 'Сумма продаж за выбранный период'),
            ('Себестоимость', summary['cost'], 'FIFO-себестоимость проданных лотов'),
            ('Расходы', summary['expenses'], 'Комиссия, логистика и реклама за период'),
            ('Прибыль', summary['profit'], 'Выручка − себестоимость − расходы'),
            ('Маржинальность', summary['margin'], 'Прибыль ÷ выручка × 100'),
            ('Количество товаров в остатках', inventory_qty, 'Текущий остаток, без ограничения периодом'),
            ('Стоимость остатков', inventory_cost, 'Текущая стоимость оставшихся лотов'),
        ]
        self._add_sheet(
            workbook,
            'Сводка',
            ['Показатель', 'Значение', 'Пояснение'],
            rows,
            currency_rows={3, 4, 5, 6, 9},
            percentage_rows={7},
        )

    def _add_sales_sheet(self, workbook: Workbook, sales_data: list[tuple[Any, ...]]) -> None:
        rows = []
        for row in sales_data:
            (
                sale_id,
                sale_date,
                product_name,
                marketplace,
                qty,
                unit_price,
                revenue,
                cost,
                commission,
                logistics,
                advertising,
                external_id,
            ) = row
            rows.append(
                (
                    self._excel_datetime(sale_date),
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
        self._add_sheet(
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

    def _add_purchases_sheet(
        self,
        workbook: Workbook,
        purchase_rows: list[tuple[Any, ...]],
    ) -> None:
        self._add_sheet(
            workbook,
            'Закупки',
            ['Дата', 'ID закупки', 'Товар', 'Количество', 'Цена за шт., ₽', 'Сумма, ₽', 'Внешний ID'],
            [(self._excel_datetime(row[0]), str(row[1]), *row[2:]) for row in purchase_rows],
            currency_columns={5, 6},
            date_columns={1},
        )

    def _add_expenses_sheet(
        self,
        workbook: Workbook,
        expense_rows: list[tuple[Any, ...]],
    ) -> None:
        self._add_sheet(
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
            [(self._excel_datetime(row[0]), str(row[1]), str(row[2]), *row[3:]) for row in expense_rows],
            currency_columns={6, 7, 8, 9},
            date_columns={1},
        )

    def _add_returns_sheet(
        self,
        workbook: Workbook,
        return_rows: list[tuple[Any, ...]],
    ) -> None:
        self._add_sheet(
            workbook,
            'Возвраты',
            ['Дата', 'ID возврата', 'ID продажи', 'Товар', 'Площадка', 'Количество', 'Причина', 'Внешний ID'],
            [(self._excel_datetime(row[0]), str(row[1]), str(row[2]), *row[3:]) for row in return_rows],
            date_columns={1},
        )

    def _add_inventory_sheets(
        self,
        workbook: Workbook,
        inventory: list[dict[str, Any]],
        inventory_lots: list[dict[str, Any]],
    ) -> None:
        self._add_sheet(
            workbook,
            'Остатки по товарам',
            ['Товар', 'ID товара', 'Количество в остатке', 'Стоимость, ₽'],
            [(item['product_name'], item['product_id'], item['qty_remaining'], item['cost']) for item in inventory],
            currency_columns={4},
        )
        self._add_sheet(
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
                (
                    lot['product_name'],
                    lot['product_id'],
                    self._excel_datetime(lot['purchase_date']),
                    lot['lot_id'],
                    lot['qty_initial'],
                    lot['qty_remaining'],
                    lot['unit_price'],
                    lot['cost'],
                )
                for lot in inventory_lots
                if lot['qty_remaining'] > 0
            ],
            currency_columns={7, 8},
            date_columns={3},
        )

    def _add_sheet(
        self,
        workbook: Workbook,
        title: str,
        headers: list[str],
        rows: Sequence[Sequence[object]],
        currency_columns: set[int] | None = None,
        percentage_columns: set[int] | None = None,
        percentage_rows: set[int] | None = None,
        date_columns: set[int] | None = None,
        currency_rows: set[int] | None = None,
    ) -> None:
        worksheet = workbook.create_sheet(title)
        worksheet.append(headers)
        for data_row in rows:
            worksheet.append(list(data_row))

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
                    value.number_format = '#,##0 "₽"'
        for column in percentage_columns or set():
            for cell in worksheet.iter_cols(min_col=column, max_col=column, min_row=2):
                for value in cell:
                    value.number_format = '0.00"%"'
        for format_row in percentage_rows or set():
            worksheet.cell(row=format_row, column=2).number_format = '0.00"%"'
        for format_row in currency_rows or set():
            worksheet.cell(row=format_row, column=2).number_format = '#,##0 "₽"'
        for column in date_columns or set():
            for cell in worksheet.iter_cols(min_col=column, max_col=column, min_row=2):
                for value in cell:
                    value.number_format = 'dd.mm.yyyy hh:mm'

        for cells in worksheet.columns:
            column_letter = cells[0].column_letter
            max_width = max((len(str(cell.value or '')) for cell in cells), default=0)
            worksheet.column_dimensions[column_letter].width = min(max(max_width + 2, 12), 42)

    @staticmethod
    def _period_text(from_date: datetime | None, to_date: datetime | None) -> str:
        start = from_date.date().isoformat() if from_date is not None else 'начало'
        end = to_date.date().isoformat() if to_date is not None else 'текущая дата'
        return f'{start} — {end}'

    @staticmethod
    def _excel_datetime(value: datetime) -> datetime:
        return value.replace(tzinfo=None)
