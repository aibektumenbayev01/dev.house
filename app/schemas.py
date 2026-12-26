from pydantic import BaseModel, Field

class CityWeather(BaseModel):
    city: str
    country: str | None = None
    temperature_c: float = Field(..., description="Текущая температура в °C")
    wind_speed_kmh: float = Field(..., description="Скорость ветра в км/ч")
    is_day: bool

class CompareWeatherResponse(BaseModel):
    cities: list[CityWeather]
    warmest_city: str | None = None

class ErrorResponse(BaseModel):
    error: str
    detail: str