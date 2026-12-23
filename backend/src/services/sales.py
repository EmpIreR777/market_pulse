from datetime import datetime
from uuid import UUID

from src.core.exceptions import AlreadyExistsError, NotFoundError
from src.models.sale import Sale
from src.services.fifo import FifoService
from src.uow import UnitOfWork


class SalesService:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow
        self.fifo_service = FifoService(uow)

    async def create_sale(
        self,
        product_id: str,
        marketplace: str,
        sale_date: datetime,
        qty: int,
        unit_price: int,
        external_id: str,
    ) -> Sale:
        assert self.uow.sales is not None
        existing = await self.uow.sales.get_by_external_id(external_id)
        if existing is not None:
            raise AlreadyExistsError(f'Продажа с external_id={external_id} уже существует')

        product_uuid = UUID(product_id)
        assert self.uow.products is not None
        product = await self.uow.products.get(product_uuid)
        if product is None:
            raise NotFoundError(f'Товар {product_id} не найден')

        sale = await self.uow.sales.create(
            product_id=product_uuid,
            marketplace=marketplace,
            sale_date=sale_date,
            qty=qty,
            unit_price=unit_price,
            external_id=external_id,
        )
        sale.product = product

        consumptions = await self.fifo_service.consume_fifo(product_id, qty)
        await self.fifo_service.create_sale_lot_consumptions(str(sale.id), consumptions)

        await self.uow.commit()
        return sale
