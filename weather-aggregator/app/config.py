from pydantic_settings import BaseSettings
from pydantic_settings import SettingsConfigDict


class Settings(BaseSettings):
    weather_api_base_url: str = "https://api.open-meteo.com/v1"
    geo_api_base_url: str = "https://geocoding-api.open-meteo.com/v1"
    http_timeout: float = 5.0
    http_max_retries: int = 2
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()