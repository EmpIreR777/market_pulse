from datetime import datetime
from typing import Any

from src.uow import UnitOfWork


class AnalyticsService:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow

    async def get_summary(
        self,
        from_date: datetime | None,
        to_date: datetime | None,
    ) -> dict[str, Any]:
        assert self.uow.analytics is not None
        revenue, cost, expenses = await self.uow.analytics.get_summary_totals(from_date, to_date)
        profit = revenue - cost - expenses
        margin = (profit / revenue * 100) if revenue > 0 else 0.0
        return {
            'revenue': revenue,
            'cost': cost,
            'expenses': expenses,
            'profit': profit,
            'margin': round(margin, 2),
        }

    async def get_product_analytics(
        self,
        from_date: datetime | None,
        to_date: datetime | None,
    ) -> list[dict[str, Any]]:
        assert self.uow.analytics is not None
        rows, _ = await self.uow.analytics.get_grouped_products(from_date, to_date)
        return self._product_items(rows)

    async def get_marketplace_analytics(
        self,
        from_date: datetime | None,
        to_date: datetime | None,
    ) -> list[dict[str, Any]]:
        assert self.uow.analytics is not None
        rows, _ = await self.uow.analytics.get_grouped_marketplaces(from_date, to_date)
        return [self._grouped_item(row[0], row[1], row[2], row[3], 'marketplace') for row in rows]

    async def get_product_analytics_page(
        self,
        from_date: datetime | None,
        to_date: datetime | None,
        page: int,
        page_size: int,
    ) -> dict[str, Any]:
        assert self.uow.analytics is not None
        rows, total = await self.uow.analytics.get_grouped_products(from_date, to_date, page, page_size)
        return {'items': self._product_items(rows), 'total': total, 'page': page, 'page_size': page_size}

    async def get_inventory(
        self,
        as_of_date: datetime | None = None,
    ) -> list[dict[str, Any]]:
        lots = await self.get_inventory_lots(as_of_date)
        products: dict[str, dict[str, Any]] = {}
        for lot in lots:
            product_id = lot['product_id']
            item = products.setdefault(
                product_id,
                {
                    'product_id': product_id,
                    'product_name': lot['product_name'],
                    'qty_remaining': 0,
                    'cost': 0,
                },
            )
            item['qty_remaining'] += lot['qty_remaining']
            item['cost'] += lot['cost']
        return sorted(products.values(), key=lambda item: item['product_name'])

    async def get_inventory_lots(
        self,
        as_of_date: datetime | None = None,
    ) -> list[dict[str, Any]]:
        assert self.uow.inventory_lots is not None
        rows = await self.uow.inventory_lots.get_snapshot(as_of_date)
        return [
            {
                'lot_id': str(lot_id),
                'product_id': str(product_id),
                'product_name': product_name,
                'purchase_date': purchase_date,
                'qty_initial': qty_initial,
                'qty_remaining': remaining,
                'unit_price': unit_price,
                'cost': remaining * unit_price,
            }
            for (
                lot_id,
                product_id,
                product_name,
                purchase_date,
                qty_initial,
                remaining,
                unit_price,
            ) in rows
        ]

    async def get_detail(
        self,
        product_id: str,
        from_date: datetime | None,
        to_date: datetime | None,
    ) -> list[dict[str, Any]]:
        assert self.uow.analytics is not None
        rows = await self.uow.analytics.get_product_sales_detail(product_id, from_date, to_date)
        items: list[dict[str, Any]] = []
        for sale_id, sale_date, qty, unit_price, cost in rows:
            revenue = qty * unit_price
            items.append(
                {
                    'sale_id': str(sale_id),
                    'sale_date': sale_date.isoformat() if sale_date else None,
                    'qty': qty,
                    'unit_price': unit_price,
                    'revenue': revenue,
                    'cost': cost,
                    'profit': revenue - cost,
                }
            )
        return items

    async def get_product_name(self, product_id: Any) -> str | None:
        assert self.uow.products is not None
        product = await self.uow.products.get(product_id)
        return product.name if product is not None else None

    def _product_items(self, rows: list[tuple[Any, ...]]) -> list[dict[str, Any]]:
        return [
            {
                'product_id': str(product_id),
                'product_name': product_name,
                **self._grouped_item(product_id, revenue, cost, expenses, 'product_id'),
            }
            for product_id, product_name, revenue, cost, expenses in rows
        ]

    @staticmethod
    def _grouped_item(
        key: str,
        revenue: int,
        cost: int,
        expenses: int,
        key_name: str,
    ) -> dict[str, Any]:
        profit = revenue - cost - expenses
        margin = (profit / revenue * 100) if revenue > 0 else 0.0
        return {
            key_name: str(key) if key_name == 'product_id' else key,
            'revenue': revenue,
            'cost': cost,
            'expenses': expenses,
            'profit': profit,
            'margin': round(margin, 2),
        }
