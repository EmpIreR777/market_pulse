from sqlalchemy.ext.asyncio import AsyncSession

from src.models.product import Product
from src.repositories.base import BaseRepository


class ProductRepository(BaseRepository[Product]):
    """Репозиторий товаров."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Product)

    async def get_by_name(self, name: str) -> Product | None:
        return await self.get_by_field('name', name)
