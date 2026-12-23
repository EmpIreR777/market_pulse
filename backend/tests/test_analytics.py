from datetime import UTC, datetime
from uuid import uuid4

from src.services.analytics import (
    get_detail,
    get_inventory,
    get_marketplace_analytics,
    get_product_analytics,
    get_product_analytics_page,
    get_summary,
)
from src.services.purchases import create_purchase
from src.services.sales import create_sale


async def _seed_analytics_data(uow) -> dict:
    """Наполнить БД данными для аналитики.

    Ожидаемые цифры: выручка 6900, себестоимость 4000, расходы 1290,
    прибыль 1610, маржинальность 23.3%, остатки 2800.
    """
    # Товар A: только поступление, без продаж, остаток 14*200 = 2800
    product_a = await uow.products.create(name='Product A')
    await create_purchase(
        product_id=str(product_a.id),
        purchase_date=datetime(2024, 1, 1, tzinfo=UTC),
        qty=14,
        price=200,
        external_id=f'purchase-a-{uuid4()}',
        uow=uow,
    )

    # Товар B: поступление 10 шт по 100, продажа 10 шт по 200 на Ozon
    product_b = await uow.products.create(name='Product B')
    await create_purchase(
        product_id=str(product_b.id),
        purchase_date=datetime(2024, 1, 1, tzinfo=UTC),
        qty=10,
        price=100,
        external_id=f'purchase-b-{uuid4()}',
        uow=uow,
    )
    sale_b = await create_sale(
        product_id=str(product_b.id),
        marketplace='ozon',
        sale_date=datetime(2024, 1, 2, tzinfo=UTC),
        qty=10,
        unit_price=200,
        external_id=f'sale-b-{uuid4()}',
        uow=uow,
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
    await create_purchase(
        product_id=str(product_c.id),
        purchase_date=datetime(2024, 1, 1, tzinfo=UTC),
        qty=10,
        price=300,
        external_id=f'purchase-c-{uuid4()}',
        uow=uow,
    )
    await create_sale(
        product_id=str(product_c.id),
        marketplace='wb',
        sale_date=datetime(2024, 1, 3, tzinfo=UTC),
        qty=10,
        unit_price=490,
        external_id=f'sale-c-{uuid4()}',
        uow=uow,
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

    result = await get_summary(None, None, uow)
    assert result['revenue'] == 6900
    assert result['cost'] == 4000
    assert result['expenses'] == 1290
    assert result['profit'] == 1610
    assert result['margin'] == 23.33


async def test_product_analytics(uow) -> None:
    """get_product_analytics: данные по каждому товару."""
    await _seed_analytics_data(uow)

    result = await get_product_analytics(None, None, uow)
    by_product = {str(r['product_id']): r for r in result}

    product_b = await uow.products.get_by_name('Product B')
    assert product_b is not None
    pb = by_product[str(product_b.id)]
    assert pb['revenue'] == 2000
    assert pb['cost'] == 1000
    assert pb['profit'] == 1000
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

    result = await get_marketplace_analytics(None, None, uow)
    by_marketplace = {r['marketplace']: r for r in result}

    assert by_marketplace['ozon']['revenue'] == 2000
    assert by_marketplace['ozon']['cost'] == 1000
    assert by_marketplace['wb']['revenue'] == 4900
    assert by_marketplace['wb']['cost'] == 3000


async def test_inventory(uow) -> None:
    """get_inventory: остатки и стоимость остатков."""
    await _seed_analytics_data(uow)

    result = await get_inventory(uow)
    assert len(result) == 3
    product_a = await uow.products.get_by_name('Product A')
    assert product_a is not None
    pa = next(r for r in result if str(r['product_id']) == str(product_a.id))
    assert pa['qty_remaining'] == 14
    assert pa['cost'] == 2800
    assert pa['product_name'] == 'Product A'


async def test_detail(uow) -> None:
    """get_detail: детализация продажи товара."""
    data = await _seed_analytics_data(uow)
    sale_b = data['sale_b']

    result = await get_detail(str(data['product_b'].id), None, None, uow)
    assert len(result) == 1
    assert result[0]['sale_id'] == str(sale_b.id)
    assert result[0]['revenue'] == 2000
    assert result[0]['cost'] == 1000
    assert result[0]['profit'] == 1000


async def test_summary_with_date_filter(uow) -> None:
    """get_summary: фильтр по датам — продажи вне диапазона не считаются."""
    await _seed_analytics_data(uow)

    # Продажа B (2 янв) и C (3 янв) — обе в январе, всё считается
    result = await get_summary(
        datetime(2024, 1, 1, tzinfo=UTC),
        datetime(2024, 1, 31, tzinfo=UTC),
        uow,
    )
    assert result['revenue'] == 6900

    # Только 1 января — продаж нет (все 2 и 3 января)
    result = await get_summary(
        datetime(2024, 1, 1, tzinfo=UTC),
        datetime(2024, 1, 1, tzinfo=UTC),
        uow,
    )
    assert result['revenue'] == 0
    assert result['cost'] == 0
    assert result['profit'] == 0


async def test_product_analytics_with_date_filter(uow) -> None:
    """get_product_analytics: фильтр по датам."""
    await _seed_analytics_data(uow)

    result = await get_product_analytics(
        datetime(2024, 1, 2, tzinfo=UTC),
        datetime(2024, 1, 2, tzinfo=UTC),
        uow,
    )
    # Только продажа B 2 января
    assert len(result) == 1
    assert result[0]['revenue'] == 2000
    assert result[0]['cost'] == 1000


async def test_marketplace_analytics_with_date_filter(uow) -> None:
    """get_marketplace_analytics: фильтр по датам."""
    await _seed_analytics_data(uow)

    result = await get_marketplace_analytics(
        datetime(2024, 1, 3, tzinfo=UTC),
        datetime(2024, 1, 3, tzinfo=UTC),
        uow,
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

    first_page = await get_product_analytics_page(None, None, 1, 10, uow)
    second_page = await get_product_analytics_page(None, None, 2, 10, uow)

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

    result = await get_detail(
        str(data['product_b'].id),
        datetime(2024, 1, 2, tzinfo=UTC),
        datetime(2024, 1, 2, tzinfo=UTC),
        uow,
    )
    assert len(result) == 1
    assert result[0]['revenue'] == 2000

    result = await get_detail(
        str(data['product_b'].id),
        datetime(2024, 1, 1, tzinfo=UTC),
        datetime(2024, 1, 1, tzinfo=UTC),
        uow,
    )
    assert len(result) == 0
