from datetime import UTC, datetime
from io import BytesIO

from openpyxl import load_workbook

from src.services.reports import ReportService


async def test_excel_report_contains_financial_summary_and_current_lot_inventory(
    uow,
    test_product,
    test_purchase,
    test_sale,
) -> None:
    assert uow.expenses is not None
    await uow.expenses.create(
        sale_id=test_sale.id,
        marketplace=test_sale.marketplace,
        product_id=test_product.id,
        commission=10,
        logistics=20,
        advertising=30,
        external_id='report-test-expense',
    )
    await uow.commit()

    service = ReportService(uow)
    content = await service.build_excel_report(None, None)
    workbook = load_workbook(BytesIO(content), data_only=True)

    assert workbook.sheetnames == [
        'Сводка',
        'По товарам',
        'По площадкам',
        'Продажи',
        'Закупки',
        'Расходы',
        'Возвраты',
        'Остатки по товарам',
        'Остатки по лотам',
    ]
    summary = {row[0]: row[1] for row in workbook['Сводка'].iter_rows(min_row=2, values_only=True)}
    assert summary['Выручка'] == 1000
    assert summary['Себестоимость'] == 500
    assert summary['Расходы'] == 60
    assert summary['Прибыль'] == 440
    assert summary['Количество товаров в остатках'] == 5
    assert summary['Стоимость остатков'] == 500

    sale = next(workbook['Продажи'].iter_rows(min_row=2, values_only=True))
    assert sale[6:12] == (1000, 500, 10, 20, 30, 440)

    period_report = await service.build_excel_report(None, datetime(2024, 1, 1, 23, 59, 59, tzinfo=UTC))
    period_workbook = load_workbook(BytesIO(period_report), data_only=True)
    period_summary = {row[0]: row[1] for row in period_workbook['Сводка'].iter_rows(min_row=2, values_only=True)}
    assert period_summary['Выручка'] == 0
    assert period_summary['Количество товаров в остатках'] == 10
    assert period_summary['Стоимость остатков'] == 1000
    assert period_workbook['Продажи'].max_row == 1
    assert period_workbook['Закупки'].max_row == 2
    historical_lot = next(period_workbook['Остатки по лотам'].iter_rows(min_row=2, values_only=True))
    assert historical_lot[5] == 10
