from datetime import UTC, datetime
from uuid import uuid4

from src.services.analytics import AnalyticsService
from src.services.purchases import PurchaseService
from src.services.sales import SalesService


async def _seed_analytics_data(uow) -> dict:
    """Наполнить БД данными для аналитики.

    Ожидаемые цифры: выручка 6900, себестоимость 4000, расходы 1290,
    прибыль 1610, маржинальность 23.3%, остатки 2800.
    """
    purchase_service = PurchaseService(uow)
    sales_service = SalesService(uow)

    # Товар A: только поступление, без продаж, остаток 14*200 = 2800
    product_a = await uow.products.create(name='Product A')
    await purchase_service.create_purchase(
        product_id=str(product_a.id),
        purchase_date=datetime(2024, 1, 1, tzinfo=UTC),
        qty=14,
        price=200,
        external_id=f'purchase-a-{uuid4()}',
    )

    # Товар B: поступление 10 шт по 100, продажа 10 шт по 200 на Ozon
    product_b = await uow.products.create(name='Product B')
    await purchase_service.create_purchase(
        product_id=str(product_b.id),
        purchase_date=datetime(2024, 1, 1, tzinfo=UTC),
        qty=10,
        price=100,
        external_id=f'purchase-b-{uuid4()}',
    )
    sale_b = await sales_service.create_sale(
        product_id=str(product_b.id),
        marketplace='ozon',
        sale_date=datetime(2024, 1, 2, tzinfo=UTC),
        qty=10,
        unit_price=200,
        external_id=f'sale-b-{uuid4()}',
    )
    await uow.expenses.create(
        sale_id=sale_b.id,
        marketplace='ozon',
        product_id=product_b.id,
        commission=500,
        logistics=400,
        advertising=390,
        external_id=f'expense-b-{uuid4()}',
    )

    # Товар C: поступление 10 шт по 300, продажа 10 шт по 490 на WB
    product_c = await uow.products.create(name='Product C')
    await purchase_service.create_purchase(
        product_id=str(product_c.id),
        purchase_date=datetime(2024, 1, 1, tzinfo=UTC),
        qty=10,
        price=300,
        external_id=f'purchase-c-{uuid4()}',
    )
    await sales_service.create_sale(
        product_id=str(product_c.id),
        marketplace='wb',
        sale_date=datetime(2024, 1, 3, tzinfo=UTC),
        qty=10,
        unit_price=490,
        external_id=f'sale-c-{uuid4()}',
    )

    await uow.commit()
    return {
        'product_a': product_a,
        'product_b': product_b,
        'product_c': product_c,
        'sale_b': sale_b,
    }


async def test_summary(uow) -> None:
    """get_summary: выручка 6900, себестоимость 4000, расходы 1290,
    прибыль 1610, маржинальность 23.3%."""
    await _seed_analytics_data(uow)

    result = await AnalyticsService(uow).get_summary(None, None)
    assert result['revenue'] == 6900
    assert result['cost'] == 4000
    assert result['expenses'] == 1290
    assert result['profit'] == 1610
    assert result['margin'] == 23.33


async def test_product_analytics(uow) -> None:
    """get_product_analytics: данные по каждому товару."""
    await _seed_analytics_data(uow)

    result = await AnalyticsService(uow).get_product_analytics(None, None)
    by_product = {str(r['product_id']): r for r in result}

    product_b = await uow.products.get_by_name('Product B')
    assert product_b is not None
    pb = by_product[str(product_b.id)]
    assert pb['revenue'] == 2000
    assert pb['cost'] == 1000
    assert pb['expenses'] == 1290
    assert pb['profit'] == -290
    assert pb['product_name'] == 'Product B'

    product_c = await uow.products.get_by_name('Product C')
    assert product_c is not None
    pc = by_product[str(product_c.id)]
    assert pc['revenue'] == 4900
    assert pc['cost'] == 3000
    assert pc['profit'] == 1900


async def test_marketplace_analytics(uow) -> None:
    """get_marketplace_analytics: данные по площадкам."""
    await _seed_analytics_data(uow)

    result = await AnalyticsService(uow).get_marketplace_analytics(None, None)
    by_marketplace = {r['marketplace']: r for r in result}

    assert by_marketplace['ozon']['revenue'] == 2000
    assert by_marketplace['ozon']['cost'] == 1000
    assert by_marketplace['wb']['revenue'] == 4900
    assert by_marketplace['wb']['cost'] == 3000


async def test_inventory(uow) -> None:
    """get_inventory: остатки и стоимость остатков."""
    await _seed_analytics_data(uow)

    result = await AnalyticsService(uow).get_inventory()
    assert len(result) == 3
    product_a = await uow.products.get_by_name('Product A')
    assert product_a is not None
    pa = next(r for r in result if str(r['product_id']) == str(product_a.id))
    assert pa['qty_remaining'] == 14
    assert pa['cost'] == 2800
    assert pa['product_name'] == 'Product A'


async def test_inventory_at_period_end_uses_only_purchases_and_sales_to_that_date(uow) -> None:
    data = await _seed_analytics_data(uow)

    historical = await AnalyticsService(uow).get_inventory(
        datetime(2024, 1, 2, 23, 59, 59, tzinfo=UTC),
    )
    historical_by_id = {item['product_id']: item for item in historical}
    product_b_id = str(data['product_b'].id)
    product_c_id = str(data['product_c'].id)

    assert historical_by_id[product_b_id]['qty_remaining'] == 0
    assert historical_by_id[product_c_id]['qty_remaining'] == 10
    assert historical_by_id[product_c_id]['cost'] == 3000

    current = await AnalyticsService(uow).get_inventory()
    current_by_id = {item['product_id']: item for item in current}
    assert current_by_id[product_c_id]['qty_remaining'] == 0


async def test_detail(uow) -> None:
    """get_detail: детализация продажи товара."""
    data = await _seed_analytics_data(uow)
    sale_b = data['sale_b']

    result = await AnalyticsService(uow).get_detail(str(data['product_b'].id), None, None)
    assert len(result) == 1
    assert result[0]['sale_id'] == str(sale_b.id)
    assert result[0]['revenue'] == 2000
    assert result[0]['cost'] == 1000
    assert result[0]['profit'] == 1000


async def test_summary_with_date_filter(uow) -> None:
    """get_summary: фильтр по датам — продажи вне диапазона не считаются."""
    await _seed_analytics_data(uow)

    # Продажа B (2 янв) и C (3 янв) — обе в январе, всё считается
    result = await AnalyticsService(uow).get_summary(
        datetime(2024, 1, 1, tzinfo=UTC),
        datetime(2024, 1, 31, tzinfo=UTC),
    )
    assert result['revenue'] == 6900

    # Только 1 января — продаж нет (все 2 и 3 января)
    result = await AnalyticsService(uow).get_summary(
        datetime(2024, 1, 1, tzinfo=UTC),
        datetime(2024, 1, 1, tzinfo=UTC),
    )
    assert result['revenue'] == 0
    assert result['cost'] == 0
    assert result['profit'] == 0


async def test_product_analytics_with_date_filter(uow) -> None:
    """get_product_analytics: фильтр по датам."""
    await _seed_analytics_data(uow)

    result = await AnalyticsService(uow).get_product_analytics(
        datetime(2024, 1, 2, tzinfo=UTC),
        datetime(2024, 1, 2, tzinfo=UTC),
    )
    # Только продажа B 2 января
    assert len(result) == 1
    assert result[0]['revenue'] == 2000
    assert result[0]['cost'] == 1000


async def test_marketplace_analytics_with_date_filter(uow) -> None:
    """get_marketplace_analytics: фильтр по датам."""
    await _seed_analytics_data(uow)

    result = await AnalyticsService(uow).get_marketplace_analytics(
        datetime(2024, 1, 3, tzinfo=UTC),
        datetime(2024, 1, 3, tzinfo=UTC),
    )
    # Только продажа C 3 января на WB
    assert len(result) == 1
    assert result[0]['marketplace'] == 'wb'
    assert result[0]['revenue'] == 4900


async def test_product_analytics_page_returns_only_requested_page(uow) -> None:
    product_names: dict[str, str] = {}
    for index in range(11):
        product = await uow.products.create(name=f'Page Product {index}')
        product_names[str(product.id)] = product.name
        await uow.sales.create(
            product_id=product.id,
            marketplace='wb',
            sale_date=datetime(2024, 1, 2, tzinfo=UTC),
            qty=1,
            unit_price=100,
            external_id=f'page-sale-{index}-{uuid4()}',
        )
    await uow.commit()

    service = AnalyticsService(uow)
    first_page = await service.get_product_analytics_page(None, None, 1, 10)
    second_page = await service.get_product_analytics_page(None, None, 2, 10)

    assert len(first_page['items']) == 10
    assert first_page['total'] == 11
    assert second_page['page'] == 2
    assert len(second_page['items']) == 1
    assert first_page['items'][0]['product_id'] != second_page['items'][0]['product_id']
    first_item = first_page['items'][0]
    assert first_item['product_name'] == product_names[first_item['product_id']]


async def test_detail_with_date_filter(uow) -> None:
    """get_detail: фильтр по датам."""
    data = await _seed_analytics_data(uow)

    result = await AnalyticsService(uow).get_detail(
        str(data['product_b'].id),
        datetime(2024, 1, 2, tzinfo=UTC),
        datetime(2024, 1, 2, tzinfo=UTC),
    )
    assert len(result) == 1
    assert result[0]['revenue'] == 2000

    result = await AnalyticsService(uow).get_detail(
        str(data['product_b'].id),
        datetime(2024, 1, 1, tzinfo=UTC),
        datetime(2024, 1, 1, tzinfo=UTC),
    )
    assert len(result) == 0


async def test_exact_expim_task_data(uow) -> None:
    """Точные исходные данные задания EXPIM с расчётом по FIFO."""
    purchase_service = PurchaseService(uow)
    sales_service = SalesService(uow)

    product_a = await uow.products.create(name='Товар А')
    await purchase_service.create_purchase(
        product_id=str(product_a.id),
        purchase_date=datetime(2025, 12, 1, tzinfo=UTC),
        qty=1,
        price=800,
        external_id='expim-a-purchase-1',
    )
    await purchase_service.create_purchase(
        product_id=str(product_a.id),
        purchase_date=datetime(2025, 12, 3, tzinfo=UTC),
        qty=3,
        price=1000,
        external_id='expim-a-purchase-2',
    )

    product_b = await uow.products.create(name='Товар Б')
    await purchase_service.create_purchase(
        product_id=str(product_b.id),
        purchase_date=datetime(2025, 12, 4, tzinfo=UTC),
        qty=5,
        price=600,
        external_id='expim-b-purchase',
    )

    sale_a_ozon = await sales_service.create_sale(
        product_id=str(product_a.id),
        marketplace='ozon',
        sale_date=datetime(2025, 12, 5, tzinfo=UTC),
        qty=2,
        unit_price=1500,
        external_id='expim-a-sale-ozon',
    )
    sale_a_wb = await sales_service.create_sale(
        product_id=str(product_a.id),
        marketplace='wb',
        sale_date=datetime(2025, 12, 6, tzinfo=UTC),
        qty=1,
        unit_price=1500,
        external_id='expim-a-sale-wb',
    )
    sale_b = await sales_service.create_sale(
        product_id=str(product_b.id),
        marketplace='ozon',
        sale_date=datetime(2025, 12, 7, tzinfo=UTC),
        qty=2,
        unit_price=1200,
        external_id='expim-b-sale',
    )

    await uow.expenses.create(
        sale_id=sale_a_ozon.id,
        marketplace='ozon',
        product_id=product_a.id,
        commission=300,
        logistics=100,
        advertising=150,
        external_id='expim-a-expense-ozon',
    )
    await uow.expenses.create(
        sale_id=sale_a_wb.id,
        marketplace='wb',
        product_id=product_a.id,
        commission=150,
        logistics=50,
        advertising=100,
        external_id='expim-a-expense-wb',
    )
    await uow.expenses.create(
        sale_id=sale_b.id,
        marketplace='ozon',
        product_id=product_b.id,
        commission=240,
        logistics=120,
        advertising=80,
        external_id='expim-b-expense',
    )
    await uow.commit()

    summary = await AnalyticsService(uow).get_summary(None, None)
    assert summary == {
        'revenue': 6900,
        'cost': 4000,
        'expenses': 1290,
        'profit': 1610,
        'margin': 23.33,
    }

    inventory = await AnalyticsService(uow).get_inventory()
    inventory_by_name = {item['product_name']: item for item in inventory}
    assert inventory_by_name['Товар А']['qty_remaining'] == 1
    assert inventory_by_name['Товар А']['cost'] == 1000
    assert inventory_by_name['Товар Б']['qty_remaining'] == 3
    assert inventory_by_name['Товар Б']['cost'] == 1800
