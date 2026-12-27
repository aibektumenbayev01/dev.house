from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.client import WeatherClient
from app.repositories.weather import WeatherRepository
from app.services.weather import WeatherService


def get_weather_client() -> WeatherClient:
    return WeatherClient()


def get_weather_repository(
    session: AsyncSession = Depends(get_db)
) -> WeatherRepository:

    return WeatherRepository(session)


def get_weather_service(
    repository: WeatherRepository = Depends(
        get_weather_repository
    ),

    client: WeatherClient = Depends(
        get_weather_client
    )

) -> WeatherService:

    return WeatherService(
        repository=repository,
        client=client
    )