from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Настройки приложения, читаемые из переменных окружения или файла .env."""

    app_name: str = "Гостиничная система"
    debug: bool = True
    secret_key: str = "hotel-super-secret-key-change-in-production-2026"
    api_v1_prefix: str = "/api/v1"

    database_url: str = "postgresql+asyncpg://hotel_admin:hotel_pass@localhost:5437/hotel_db"
    redis_url: str = "redis://localhost:6381/0"

    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7

    admin_email: str = "admin@hotel.ru"
    admin_username: str = "admin"
    admin_password: str = "Admin123!"

    test_database_url: str | None = None
    test_redis_url: str | None = None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


settings = Settings()
