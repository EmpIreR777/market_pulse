import logging

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)


async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """422 на невалидные входные данные Pydantic."""
    logger.warning('Validation error on %s %s: %s', request.method, request.url.path, exc.errors())
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={'detail': exc.errors()},
    )


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """500 на любую неожиданную ошибку — наружу не отдаём детали, только в лог/Sentry."""
    logger.exception('Unhandled error on %s %s', request.method, request.url.path)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={'detail': 'Internal Server Error'},
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Подключить глобальные обработчики ошибок к приложению."""
    # Starlette типизирует add_exception_handler под базовый Exception, а для конкретного
    # RequestValidationError наш хендлер уже по типу — поэтому точечный ignore с пояснением.
    app.add_exception_handler(RequestValidationError, validation_exception_handler)  # type: ignore[arg-type]
    app.add_exception_handler(Exception, unhandled_exception_handler)
