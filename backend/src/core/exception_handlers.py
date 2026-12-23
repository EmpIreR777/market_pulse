import logging

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from src.core.exceptions import AlreadyExistsError, AppError, NotFoundError, ValidationError

logger = logging.getLogger(__name__)


async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """422 на невалидные входные данные Pydantic."""
    logger.warning('Validation error on %s %s: %s', request.method, request.url.path, exc.errors())
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={'detail': exc.errors()},
    )


async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    """Обработка кастомных исключений приложения -> HTTP-коды."""
    logger.warning('App error on %s %s: %s', request.method, request.url.path, exc.message)
    return JSONResponse(
        status_code=exc.status_code,
        content={'detail': exc.message},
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
    app.add_exception_handler(RequestValidationError, validation_exception_handler)  # type: ignore[arg-type]
    app.add_exception_handler(AppError, app_error_handler)  # type: ignore[arg-type]
    app.add_exception_handler(NotFoundError, app_error_handler)  # type: ignore[arg-type]
    app.add_exception_handler(AlreadyExistsError, app_error_handler)  # type: ignore[arg-type]
    app.add_exception_handler(ValidationError, app_error_handler)  # type: ignore[arg-type]
    app.add_exception_handler(Exception, unhandled_exception_handler)
