import httpx
import pytest
import respx

from fastapi.testclient import TestClient
from app.config import settings
from app.main import app

client = TestClient(app)

@respx.mock
def test_get_weather_success():
    respx.get(f"{settings.geo_api_base_url}/search").mock(
        return_value=httpx.Response(
            200,
            json={
                "results": [
                    {"name": "Astana", "country": "Kazakhstan", "latitude": 51.16, "longitude": 71.47}
                ]
            },
        )
    )
    respx.get(f"{settings.weather_api_base_url}/forecast").mock(
        return_value=httpx.Response(
            200,
            json={"current": {"temperature_2m": -5.5, "wind_speed_10m": 12.0, "is_day": 1}},
        )
    )

    response = client.get("/weather/Astana")
    assert response.status_code == 200
    assert response.json() == {
        "city": "Astana",
        "country": "Kazakhstan",
        "temperature_c": -5.5,
        "wind_speed_kmh": 12.0,
        "is_day": True,
    }

@respx.mock
def test_city_not_found():
    respx.get(f"{settings.geo_api_base_url}/search").mock(
        return_value=httpx.Response(200, json={})
    )

    response = client.get("/weather/NoSuchCity123")
    assert response.status_code == 404
    assert response.json()["error"] == "city_not_found"


@respx.mock
def test_external_api_5xx_returns_502():
    route = respx.get(f"{settings.geo_api_base_url}/search").mock(
        return_value=httpx.Response(503, text="Service Unavailable")
    )
    response = client.get("/weather/Astana")
    assert response.status_code == 502
    assert response.json()["error"] == "external_api_error"
    assert route.call_count == settings.http_max_retries + 1

@respx.mock
def test_compare_weather_parallel():
    def geo_side_effect(request: httpx.Request):
        name = request.url.params["name"]
        if name == "Astana":
            return httpx.Response(
                200, json={"results": [{"name": "Astana", "country": "Kazakhstan", "latitude": 51.1, "longitude": 71.4}]}
            )
        return httpx.Response(
            200, json={"results": [{"name": "Almaty", "country": "Kazakhstan", "latitude": 43.2, "longitude": 76.9}]}
        )

    def weather_side_effect(request: httpx.Request):
        lat = float(request.url.params["latitude"])
        temp = -8.0 if lat > 50 else 2.5
        return httpx.Response(
            200, json={"current": {"temperature_2m": temp, "wind_speed_10m": 5.0, "is_day": 0}}
        )

    respx.get(f"{settings.geo_api_base_url}/search").mock(side_effect=geo_side_effect)
    respx.get(f"{settings.weather_api_base_url}/forecast").mock(side_effect=weather_side_effect)
    response = client.get("/weather/compare/batch?cities=Astana&cities=Almaty")
    assert response.status_code == 200
    data = response.json()
    assert data["warmest_city"] == "Almaty"
    assert len(data["cities"]) == 2