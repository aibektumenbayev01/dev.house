from pydantic_settings import BaseSettings, SettingsConfigDict
class Settings(BaseSettings):

    weather_api_base_url: str = "https://api.open-meteo.com/v1"

    geo_api_base_url: str = "https://geocoding-api.open-meteo.com/v1"

    http_timeout: float = 5.0

    http_max_retries: int = 2

    database_url: str = (
        "postgresql+psycopg://weather:weather@localhost:5434/weather_db"
    )

    cache_ttl_seconds: int = 300

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8"
    )


settings = Settings()

DATABASE_URL = settings.database_url
CACHE_TTL_SECONDS = settings.cache_ttl_seconds