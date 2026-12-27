from fastapi import APIRouter, Depends, Query

from app.dependencies import get_weather_service
from app.services.weather import WeatherService

from app.schemas import (
    CityWeather,
    CompareWeatherResponse,
    ErrorResponse
)


router = APIRouter(tags=["Weather"])


@router.get(
    "/weather/{city}",
    response_model=CityWeather,
    responses={
        404: {"model": ErrorResponse},
        502: {"model": ErrorResponse}
    }
)
async def get_weather(
    city: str,
    service: WeatherService = Depends(
        get_weather_service
    )
):

    return await service.get_weather(city)


@router.get(
    "/weather/compare/batch",
    response_model=CompareWeatherResponse,
    responses={
        404: {"model": ErrorResponse},
        502: {"model": ErrorResponse}
    }
)
async def compare_weather(
    cities: list[str] = Query(
        ...,
        min_length=2,
        description="Список городов для сравнения"
    ),

    service: WeatherService = Depends(
        get_weather_service
    )
):

    return await service.compare_weather(cities)