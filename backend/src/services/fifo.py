from typing import Any
from uuid import UUID

from sqlalchemy import delete, select, update

from src.core.exceptions import ValidationError
from src.models.inventory_lot import InventoryLot
from src.models.sale import Sale
from src.models.sale_lot_consumption import SaleLotConsumption
from src.uow import UnitOfWork


class FifoService:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow

    async def consume_fifo(self, product_id: str, qty: int) -> list[dict[str, Any]]:
        if qty <= 0:
            raise ValidationError('Количество для списания должно быть положительным')

        assert self.uow.inventory_lots is not None
        lots = await self.uow.inventory_lots.get_available_for_product(UUID(product_id))

        remaining = qty
        consumptions: list[dict[str, Any]] = []
        for lot in lots:
            if remaining <= 0:
                break
            take = min(remaining, lot.qty_remaining)
            lot.qty_remaining -= take
            remaining -= take
            consumptions.append(
                {
                    'lot_id': lot.id,
                    'qty': take,
                    'unit_price': lot.unit_price,
                    'cost': take * lot.unit_price,
                }
            )

        if remaining > 0:
            raise ValidationError(f'Недостаточно остатка товара {product_id}: нужно {qty}, доступно {qty - remaining}')
        return consumptions

    async def create_sale_lot_consumptions(
        self,
        sale_id: str,
        consumptions: list[dict[str, Any]],
    ) -> list[SaleLotConsumption]:
        assert self.uow.sale_lot_consumptions is not None
        created: list[SaleLotConsumption] = []
        for item in consumptions:
            created.append(
                await self.uow.sale_lot_consumptions.create(
                    sale_id=UUID(sale_id),
                    lot_id=item['lot_id'],
                    qty=item['qty'],
                    unit_price=item['unit_price'],
                    cost=item['cost'],
                )
            )
        return created

    async def recalculate_fifo_for_product(self, product_id: str) -> None:
        product_uuid = UUID(product_id)
        assert self.uow.session is not None

        await self.uow.session.execute(
            delete(SaleLotConsumption).where(
                SaleLotConsumption.sale_id.in_(
                    select(Sale.id).where(Sale.product_id == product_uuid),
                ),
            ),
        )
        await self.uow.session.execute(
            update(InventoryLot)
            .where(InventoryLot.product_id == product_uuid)
            .values(qty_remaining=InventoryLot.qty_initial),
        )

        lots_result = await self.uow.session.execute(
            select(InventoryLot)
            .where(InventoryLot.product_id == product_uuid)
            .order_by(InventoryLot.purchase_date, InventoryLot.id),
        )
        lots = list(lots_result.scalars().all())

        sales_result = await self.uow.session.execute(
            select(Sale).where(Sale.product_id == product_uuid).order_by(Sale.sale_date, Sale.id),
        )
        sales = list(sales_result.scalars().all())

        for sale in sales:
            remaining = sale.qty
            available_lots = [lot for lot in lots if lot.purchase_date <= sale.sale_date]
            for lot in available_lots:
                if remaining <= 0:
                    break
                take = min(remaining, lot.qty_remaining)
                if take == 0:
                    continue
                lot.qty_remaining -= take
                remaining -= take
                self.uow.session.add(
                    SaleLotConsumption(
                        sale_id=sale.id,
                        lot_id=lot.id,
                        qty=take,
                        unit_price=lot.unit_price,
                        cost=take * lot.unit_price,
                    ),
                )
            if remaining > 0:
                raise ValidationError(
                    f'Недостаточно остатка товара {product_id} на дату {sale.sale_date}: '
                    f'нужно {sale.qty}, не хватает {remaining}'
                )
