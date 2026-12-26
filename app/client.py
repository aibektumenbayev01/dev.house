import asyncio
import httpx

from app.config import settings
from app.exceptions import CityNotFoundError
from app.exceptions import ExternalAPIError
from app.schemas import CityWeather

class WeatherClient:
    def __init__(
        self,
        weather_base_url: str = settings.weather_api_base_url,
        geo_base_url: str = settings.geo_api_base_url,
        timeout: float = settings.http_timeout,
        max_retries: int = settings.http_max_retries,
    ):
        self.weather_base_url = weather_base_url.rstrip("/")
        self.geo_base_url = geo_base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries

    async def _get_with_retry(self, url: str, params: dict) -> dict:
        last_error: Exception | None = None

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            for attempt in range(self.max_retries + 1):
                try:
                    response = await client.get(url, params=params)
                    if response.status_code >= 500:
                        raise httpx.HTTPStatusError(
                            f"Upstream 5xx error: {response.status_code}",
                            request=response.request,
                            response=response,
                        )
                    response.raise_for_status()
                    return response.json()
                except (httpx.TimeoutException, httpx.HTTPStatusError) as exc:
                    last_error = exc
                    is_5xx = (
                        isinstance(exc, httpx.HTTPStatusError)
                        and exc.response.status_code >= 500
                    )
                    should_retry = isinstance(exc, httpx.TimeoutException) or is_5xx
                    if not should_retry or attempt == self.max_retries:
                        break
                    await asyncio.sleep(0.2 * (attempt + 1))
                except httpx.RequestError as exc:
                    raise ExternalAPIError(f"Network error is: {exc}") from exc

        raise ExternalAPIError(
            f"External weather API failed after retries: {last_error}"
        )

    async def get_coordinates(self, city: str) -> dict:
        data = await self._get_with_retry(
            f"{self.geo_base_url}/search",
            params={"name": city, "count": 1, "language": "en", "format": "json"},
        )
        results = data.get("results")
        if not results:
            raise CityNotFoundError(city)
        return results[0]

    async def get_city_weather(self, city: str) -> CityWeather:
        location = await self.get_coordinates(city)
        weather_data = await self._get_with_retry(
            f"{self.weather_base_url}/forecast",
            params={
                "latitude": location["latitude"],
                "longitude": location["longitude"],
                "current": "temperature_2m,wind_speed_10m,is_day",
            },
        )
        current = weather_data.get("current", {})
        return CityWeather(
            city=location["name"],
            country=location.get("country"),
            temperature_c=current["temperature_2m"],
            wind_speed_kmh=current["wind_speed_10m"],
            is_day=bool(current["is_day"]),
        )