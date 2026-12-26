import asyncio
from fastapi import Depends, FastAPI, Query
from fastapi.responses import JSONResponse
from app.client import WeatherClient
from app.exceptions import CityNotFoundError, ExternalAPIError
from app.schemas import CityWeather, CompareWeatherResponse, ErrorResponse

app = FastAPI(title="Weather Aggregator API", version="1.0.0")

def get_weather_client() -> WeatherClient:
    return WeatherClient()

@app.exception_handler(ExternalAPIError)
async def external_api_error_handler(_, exc: ExternalAPIError):
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(error="external_api_error", detail=exc.detail).model_dump(),
    )

@app.exception_handler(CityNotFoundError)
async def city_not_found_handler(_, 
                                 exc: CityNotFoundError):
    return JSONResponse(
        status_code=404,
        content=ErrorResponse(error="city_not_found", detail=str(exc)).model_dump(),
    )

@app.get(
    "/weather/{city}",
    response_model=CityWeather,
    responses={404: {"model": ErrorResponse}, 502: {"model": ErrorResponse}},
)
async def get_weather(city: str, client: WeatherClient = Depends(get_weather_client),
):
    return await client.get_city_weather(city)

@app.get(
    "/weather/compare/batch",
    response_model=CompareWeatherResponse,
    responses={404: {"model": ErrorResponse}, 502: {"model": ErrorResponse}},
)
async def compare_weather(
    cities: list[str] = Query(..., min_length=2, description="Список городов для сравнения"),
    client: WeatherClient = Depends(get_weather_client),
):
    results = await asyncio.gather(*(client.get_city_weather(city) for city in cities))
    warmest = max(results, key=lambda item: item.temperature_c)
    return CompareWeatherResponse(cities=list(results), warmest_city=warmest.city)