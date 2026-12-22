import logging
import time
import uuid
from collections.abc import Awaitable, Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from src.core.logging import bind_context

logger = logging.getLogger(__name__)

# Healthcheck-эндпоинты: их дёргает orchestrator каждые несколько секунд,
# поэтому их не логируем на INFO — иначе логи засоряются шумом проб.
HEALTHCHECK_PATHS = frozenset({'/health', '/health/full'})


class RequestContextMiddleware(BaseHTTPMiddleware):
    """Проставляет request_id (в лог-контекст и заголовок ответа) и замеряет время обработки."""

    async def dispatch(self, request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        request_id = request.headers.get('X-Request-ID') or uuid.uuid4().hex
        bind_context(request_id=request_id)
        started = time.perf_counter()
        response = await call_next(request)
        elapsed_ms = (time.perf_counter() - started) * 1000
        response.headers['X-Request-ID'] = request_id
        response.headers['X-Process-Time'] = f'{elapsed_ms:.2f}'

        log = logging.DEBUG if request.url.path in HEALTHCHECK_PATHS else logging.INFO
        logger.log(
            log,
            '%s %s -> %s (%.2f ms)',
            request.method,
            request.url.path,
            response.status_code,
            elapsed_ms,
        )
        return response
