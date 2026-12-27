from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import WeatherCache


class WeatherRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_cached(self, city: str) -> dict | None:

        query = select(WeatherCache.data).where(
            WeatherCache.city == city,
            WeatherCache.expires_at > datetime.now(timezone.utc)
        )

        return await self.session.scalar(query)

    async def save(
        self,
        city: str,
        data: dict,
        ttl: int
    ) -> None:

        now = datetime.now(timezone.utc)
        expires_at = now + timedelta(seconds=ttl)

        query = insert(WeatherCache).values(
            city=city,
            data=data,
            created_at=now,
            expires_at=expires_at
        )

        query = query.on_conflict_do_update(
            index_elements=[WeatherCache.city],
            set_={
                "data": data,
                "created_at": now,
                "expires_at": expires_at
            }
        )

        try:
            await self.session.execute(query)
            await self.session.commit()

        except Exception:
            await self.session.rollback()
            raise