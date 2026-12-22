from pathlib import Path

from pydantic_core import MultiHostUrl
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent  # <project>/backend/src
ENV_FILE_PATH = BASE_DIR.parent / '.env'  # <project>/backend/.env


class Settings(BaseSettings):
    """Настройки приложения, загружаемые из переменных окружения и .env файла."""

    model_config = SettingsConfigDict(env_file=str(ENV_FILE_PATH), extra='ignore')

    # --- API ---
    API_PREFIX: str = '/api/v1'
    API_VERSION: str = '0.1.0'
    API_TITLE: str = 'MarketPulse API'
    API_DESCRIPTION: str = 'API сервиса market_pulse'
    DEFAULT_PAGE_SIZE: int = 10

    # Разрешённые origin'ы для CORS (Next.js dev на 3000). Из env принимается
    # как строка через запятую, поэтому приводим к списку в валидаторе ниже.
    CORS_ORIGINS: list[str] = [
        'http://localhost:3000',
        'http://127.0.0.1:3000',
    ]

    # --- Postgres ---
    POSTGRES_HOST: str
    POSTGRES_PORT: int
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_DB: str

    def build_database_url(self, scheme: str) -> str:
        from pydantic_core import MultiHostUrl

        return str(
            MultiHostUrl.build(
                scheme=scheme,
                username=self.POSTGRES_USER,
                password=self.POSTGRES_PASSWORD,
                host=self.POSTGRES_HOST,
                port=self.POSTGRES_PORT,
                path=self.POSTGRES_DB,
            ),
        )

    @property
    def SQLALCHEMY_DB_URL(self) -> str:  # noqa: N802
        return self.build_database_url('postgresql+asyncpg')

    @property
    def SQLALCHEMY_SYNC_DB_URL(self) -> str:  # noqa: N802
        return self.build_database_url('postgresql+psycopg2')


settings = Settings()
