from datetime import datetime
from uuid import UUID

from src.core.exceptions import AlreadyExistsError, NotFoundError
from src.models.purchase import Purchase
from src.services.fifo import FifoService
from src.uow import UnitOfWork


class PurchaseService:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow

    async def create_purchase(
        self,
        product_id: str,
        purchase_date: datetime,
        qty: int,
        price: int,
        external_id: str,
    ) -> Purchase:
        assert self.uow.purchases is not None
        existing = await self.uow.purchases.get_by_external_id(external_id)
        if existing is not None:
            raise AlreadyExistsError(f'Поступление с external_id={external_id} уже существует')

        product_uuid = UUID(product_id)
        assert self.uow.products is not None
        product = await self.uow.products.get(product_uuid)
        if product is None:
            raise NotFoundError(f'Товар {product_id} не найден')

        purchase = await self.uow.purchases.create(
            product_id=product_uuid,
            purchase_date=purchase_date,
            qty=qty,
            price=price,
            external_id=external_id,
        )
        purchase.product = product

        assert self.uow.inventory_lots is not None
        await self.uow.inventory_lots.create(
            purchase_id=purchase.id,
            product_id=product_uuid,
            qty_initial=qty,
            qty_remaining=qty,
            unit_price=price,
            purchase_date=purchase_date,
        )

        await FifoService(self.uow).recalculate_fifo_for_product(str(product_uuid))
        await self.uow.commit()
        return purchase
