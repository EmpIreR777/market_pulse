from sqlalchemy.ext.asyncio import AsyncSession

from src.models.return_ import Return
from src.repositories.base import BaseRepository


class ReturnRepository(BaseRepository[Return]):
    """Репозиторий возвратов."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Return)
