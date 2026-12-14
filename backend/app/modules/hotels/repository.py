from typing import Protocol

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.hotels.models import Hotel


class IHotelRepository(Protocol):
    """Интерфейс репозитория гостиниц."""

    async def get_by_id(self, hotel_id: int) -> Hotel | None: ...
    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Hotel]: ...
    async def create(self, hotel: Hotel) -> Hotel: ...
    async def update(self, hotel: Hotel) -> Hotel: ...
    async def delete(self, hotel_id: int) -> None: ...


class HotelRepository:
    """Реализация репозитория гостиниц на SQLAlchemy."""

    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, hotel_id: int) -> Hotel | None:
        result = await self._session.execute(select(Hotel).where(Hotel.id == hotel_id))
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Hotel]:
        result = await self._session.execute(
            select(Hotel).order_by(Hotel.id).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    async def create(self, hotel: Hotel) -> Hotel:
        self._session.add(hotel)
        await self._session.commit()
        await self._session.refresh(hotel)
        return hotel

    async def update(self, hotel: Hotel) -> Hotel:
        await self._session.commit()
        await self._session.refresh(hotel)
        return hotel

    async def delete(self, hotel_id: int) -> None:
        await self._session.execute(delete(Hotel).where(Hotel.id == hotel_id))
        await self._session.commit()
