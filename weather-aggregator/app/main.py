from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.exceptions import (
    CityNotFoundError,
    ExternalAPIError
)

from app.schemas import ErrorResponse
from app.routers.weather import router
from app.dependencies import get_weather_client


app = FastAPI(
    title="Weather Aggregator API",
    version="2.0.0"
)


@app.exception_handler(ExternalAPIError)
async def external_api_error_handler(
    _,
    exc: ExternalAPIError
):
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            error="external_api_error",
            detail=exc.detail
        ).model_dump()
    )


@app.exception_handler(CityNotFoundError)
async def city_not_found_handler(
    _,
    exc: CityNotFoundError
):
    return JSONResponse(
        status_code=404,
        content=ErrorResponse(
            error="city_not_found",
            detail=str(exc)
        ).model_dump()
    )


app.include_router(router)


@app.get("/health")
def health():
    return {"status": "ok"}