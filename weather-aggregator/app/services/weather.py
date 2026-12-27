
import asyncio

from app.client import WeatherClient
from app.config import CACHE_TTL_SECONDS
from app.repositories.weather import WeatherRepository
from app.schemas import CityWeather, CompareWeatherResponse


class WeatherService:

    def __init__(
        self,
        repository: WeatherRepository,
        client: WeatherClient,
        ttl: int = CACHE_TTL_SECONDS
    ):
        self.repository = repository
        self.client = client
        self.ttl = ttl

    async def get_weather(self, city: str) -> CityWeather:

        cache_key = city.strip().casefold()

        cached = await self.repository.get_cached(cache_key)

        if cached is not None:
            return CityWeather.model_validate(cached)

        weather = await self.client.get_city_weather(city)

        await self.repository.save(
            city=cache_key,
            data=weather.model_dump(mode="json"),
            ttl=self.ttl
        )

        return weather

    async def compare_weather(
        self,
        cities: list[str]
    ) -> CompareWeatherResponse:

        results = {}
        missing = {}

        for city in cities:

            key = city.strip().casefold()

            if key in results or key in missing:
                continue

            cached = await self.repository.get_cached(key)

            if cached is not None:
                results[key] = CityWeather.model_validate(cached)
            else:
                missing[key] = city

        # Parallel requests to the external API
        if missing:

            fetched = await asyncio.gather(
                *(
                    self.client.get_city_weather(city)
                    for city in missing.values()
                )
            )

            for key, weather in zip(missing, fetched):

                await self.repository.save(
                    city=key,
                    data=weather.model_dump(mode="json"),
                    ttl=self.ttl
                )

                results[key] = weather

        ordered_results = [
            results[city.strip().casefold()]
            for city in cities
        ]

        warmest = max(
            ordered_results,
            key=lambda item: item.temperature_c
        )

        return CompareWeatherResponse(
            cities=ordered_results,
            warmest_city=warmest.city
        )
