import json
import logging
from collections.abc import AsyncIterator
from typing import Any

import redis.asyncio as aioredis

from src.core.config import settings

logger = logging.getLogger(__name__)


class RedisClient:
    """Async-клиент Redis: пул соединений + Pub/Sub-хелперы.

    Обёртывает ``redis.asyncio`` в ООП-интерфейс: соединение создаётся лениво
    (при первом обращении к ``.client``), поэтому импорт модуля и запуск
    CLI/тестов не требуют живого Redis.
    """

    def __init__(self, url: str | None = None) -> None:
        self._url = url or settings.REDIS_URL
        self._client: aioredis.Redis | None = None

    @property
    def client(self) -> aioredis.Redis:
        """Разделяемый async-клиент (лениво, со встроенным ConnectionPool)."""
        if self._client is None:
            self._client = aioredis.from_url(self._url, decode_responses=True)
        return self._client

    async def ping(self) -> bool:
        """Проверка живости соединения (используется в health/lifespan)."""
        return bool(await self.client.ping())

    async def publish(self, channel: str, event: dict[str, Any]) -> None:
        """Опубликовать событие в Pub/Sub (JSON, кириллица без юникод-эскейпов)."""
        await self.client.publish(channel, json.dumps(event, ensure_ascii=False))

    async def subscribe(self, channel: str) -> AsyncIterator[dict[str, Any]]:
        """Подписаться на канал и выдавать события как dict, пока генератор не закрыт.

        Гарантированно снимает подписку и закрывает pubsub в finally — иначе при обрыве
        соединения остались бы «висящие» подписки, доедающие слоты пула.
        """
        pubsub = self.client.pubsub()
        try:
            await pubsub.subscribe(channel)
            async for message in pubsub.listen():
                # listen() также сыпет служебные кадры (subscribe/unsubscribe) — их пропускаем.
                if message.get('type') != 'message':
                    continue
                data: str = message['data']
                yield json.loads(data)
        finally:
            await pubsub.unsubscribe(channel)
            # aclose() ещё не описан в type-stubs redis-py, но метод есть в рантайме.
            await pubsub.aclose()  # type: ignore[no-untyped-call]

    async def close(self) -> None:
        """Закрыть пул соединений (вызов при остановке приложения)."""
        if self._client is not None:
            await self._client.aclose()
            self._client = None


# Модульный синглтон — единая точка доступа к Redis в приложении.
redis_client = RedisClient()
