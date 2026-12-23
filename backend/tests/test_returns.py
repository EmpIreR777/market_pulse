from datetime import UTC, datetime

from src.routers.v1.returns import list_returns


async def test_list_returns_includes_related_sale(uow, test_product) -> None:
    sale = await uow.sales.create(
        product_id=test_product.id,
        marketplace='ozon',
        sale_date=datetime(2024, 1, 2, tzinfo=UTC),
        qty=2,
        unit_price=200,
        external_id='return-sale-test-1',
    )
    return_date = datetime(2024, 1, 3, tzinfo=UTC)
    await uow.returns.create(
        sale_id=sale.id,
        return_date=return_date,
        qty=1,
        reason='Тестовый возврат',
        external_id='return-test-1',
    )
    await uow.commit()

    result = await list_returns(None, None, 1, 10, uow)

    assert result.total == 1
    assert result.items[0].sale_id == sale.id
    assert result.items[0].sale.id == sale.id
    assert result.items[0].sale.product_name == test_product.name
    assert result.items[0].return_date == return_date
