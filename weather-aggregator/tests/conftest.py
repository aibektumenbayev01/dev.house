import pytest

from sqlalchemy import delete

from app.database import engine
from app.models import WeatherCache


@pytest.fixture(autouse=True)
def clear_cache():

    if (
        engine.url.database != "weather_test"
        or engine.url.host not in ("localhost", "127.0.0.1")
    ):
        pytest.fail("Use a local test database!")

    with engine.begin() as connection:
        connection.execute(delete(WeatherCache))

    yield

    with engine.begin() as connection:
        connection.execute(delete(WeatherCache))