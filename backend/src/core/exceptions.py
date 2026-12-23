class AppError(Exception):
    """Базовое исключение приложения."""

    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class NotFoundError(AppError):
    """Ресурс не найден (HTTP 404)."""

    def __init__(self, message: str) -> None:
        super().__init__(message, status_code=404)


class AlreadyExistsError(AppError):
    """Ресурс уже существует (HTTP 409)."""

    def __init__(self, message: str) -> None:
        super().__init__(message, status_code=409)


class ValidationError(AppError):
    """Ошибка валидации бизнес-правил (HTTP 400)."""

    def __init__(self, message: str) -> None:
        super().__init__(message, status_code=400)
