from io import BytesIO

from openpyxl import load_workbook

from src.services.reports import build_excel_report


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

    content = await build_excel_report(None, None, uow)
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
    summary = {
        row[0]: row[1]
        for row in workbook['Сводка'].iter_rows(min_row=2, values_only=True)
    }
    assert summary['Выручка'] == 1000
    assert summary['Себестоимость'] == 500
    assert summary['Расходы'] == 60
    assert summary['Прибыль'] == 440
    assert summary['Количество товаров в остатках'] == 5
    assert summary['Стоимость остатков'] == 500

    sale = next(workbook['Продажи'].iter_rows(min_row=2, values_only=True))
    assert sale[6:12] == (1000, 500, 10, 20, 30, 440)
