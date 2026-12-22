from pathlib import Path

from dotenv import load_dotenv
from pydantic import computed_field, model_validator
from pydantic_core import MultiHostUrl
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent  # <project>/backend/src
ENV_FILE_PATH = BASE_DIR.parent / '.env'  # <project>/backend/.env

load_dotenv(ENV_FILE_PATH, override=True)


class Settings(BaseSettings):
    """Настройки приложения, загружаемые из переменных окружения и .env файла."""

    model_config = SettingsConfigDict(env_file=str(ENV_FILE_PATH), extra='ignore')

    # --- API ---
    API_PREFIX: str = '/api/v1'
    API_VERSION: str = '0.1.0'
    API_TITLE: str = 'HereListen API'
    API_DESCRIPTION: str = 'API сервиса here_listen'
    DEFAULT_PAGE_SIZE: int = 10

    # Разрешённые origin'ы для CORS (dev-сервер Vite на 5173). Из env принимается
    # как строка через запятую, поэтому приводим к списку в валидаторе ниже.
    CORS_ORIGINS: list[str] = [
        'http://localhost:5173',
        'http://127.0.0.1:5173',
    ]

    # --- Безопасность / JWT ---
    SECRET_KEY: str
    JWT_ALGORITHM: str = 'HS256'
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30

    # --- Postgres ---
    POSTGRES_HOST: str
    POSTGRES_PORT: int
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_DB: str

    # --- Очереди и кэш ---
    REDIS_URL: str = 'redis://redis:6379/0'
    RABBITMQ_URL: str = 'amqp://guest:guest@rabbitmq:5672//'

    # --- Whisper ---
    WHISPER_API_KEY: str | None = None
    WHISPER_API_URL: str = 'https://api.openai.com/v1/audio/transcriptions'

    # --- LLM ---
    GIGACHAT_API_KEY: str | None = None
    CLAUDE_API_KEY: str | None = None
    DEEPSEEK_API_KEY: str | None = None
    LLM_TIMEOUT_SECONDS: int = 60

    # --- Google Sheets ---
    GOOGLE_SERVICE_ACCOUNT_JSON: str | None = None
    GOOGLE_SHEET_ID: str | None = None

    # --- Telegram ---
    TELEGRAM_BOT_TOKEN: str | None = None

    # --- Хранилище ---
    AUDIO_STORAGE_PATH: str = '/var/audio'
    PDF_STORAGE_PATH: str = '/var/pdf'
    AUDIO_RETENTION_DAYS: int = 30

    # --- Наблюдаемость ---
    LOG_LEVEL: str = 'INFO'
    SENTRY_DSN: str | None = None

    # --- Лимиты ---
    DAILY_AUDIO_HOURS_LIMIT: int = 60
    UPLOAD_RATE_LIMIT_PER_MINUTE: int = 5

    def build_database_url(self, scheme: str) -> str:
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

    @computed_field  # type: ignore[prop-decorator]
    @property
    def SQLALCHEMY_DB_URL(self) -> str:  # noqa: N802
        return self.build_database_url('postgresql+asyncpg')

    @computed_field  # type: ignore[prop-decorator]
    @property
    def SQLALCHEMY_SYNC_DB_URL(self) -> str:  # noqa: N802
        return self.build_database_url('postgresql+psycopg2')

    @model_validator(mode='after')
    def _validate_secret_key(self) -> Settings:
        if len(self.SECRET_KEY) < 32:
            raise ValueError('SECRET_KEY должен быть не короче 32 символов')
        return self


settings = Settings()
