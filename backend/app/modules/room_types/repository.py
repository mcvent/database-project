from typing import Protocol

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.modules.rooms.models import Room  # noqa: F401 — регистрация модели rooms для связи selectinload
from app.modules.room_types.models import RoomRate, RoomType


class IRoomTypeRepository(Protocol):
    """Интерфейс репозитория типов номеров и тарифов на проживание."""

    async def get_by_id(self, room_type_id: int) -> RoomType | None: ...
    async def get_details(self, room_type_id: int) -> RoomType | None: ...
    async def get_all(self, skip: int = 0, limit: int = 100) -> list[RoomType]: ...
    async def create(self, room_type: RoomType) -> RoomType: ...
    async def update(self, room_type: RoomType) -> RoomType: ...
    async def delete(self, room_type_id: int) -> None: ...
    async def get_rate_by_id(self, rate_id: int) -> RoomRate | None: ...
    async def create_rate(self, rate: RoomRate) -> RoomRate: ...
    async def update_rate(self, rate: RoomRate) -> RoomRate: ...
    async def delete_rate(self, rate_id: int) -> None: ...


class RoomTypeRepository:
    """Реализация репозитория типов номеров на SQLAlchemy."""

    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, room_type_id: int) -> RoomType | None:
        result = await self._session.execute(select(RoomType).where(RoomType.id == room_type_id))
        return result.scalar_one_or_none()

    async def get_details(self, room_type_id: int) -> RoomType | None:
        """Загружает тип номера вместе с номерами и тарифами одним запросом без N+1."""
        result = await self._session.execute(
            select(RoomType)
            .where(RoomType.id == room_type_id)
            .options(
                selectinload(RoomType.rooms),
                selectinload(RoomType.room_rates),
            )
        )
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[RoomType]:
        result = await self._session.execute(
            select(RoomType).order_by(RoomType.id).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    async def create(self, room_type: RoomType) -> RoomType:
        self._session.add(room_type)
        await self._session.commit()
        await self._session.refresh(room_type)
        return room_type

    async def update(self, room_type: RoomType) -> RoomType:
        await self._session.commit()
        await self._session.refresh(room_type)
        return room_type

    async def delete(self, room_type_id: int) -> None:
        await self._session.execute(delete(RoomType).where(RoomType.id == room_type_id))
        await self._session.commit()

    async def get_rate_by_id(self, rate_id: int) -> RoomRate | None:
        result = await self._session.execute(select(RoomRate).where(RoomRate.id == rate_id))
        return result.scalar_one_or_none()

    async def create_rate(self, rate: RoomRate) -> RoomRate:
        self._session.add(rate)
        await self._session.commit()
        await self._session.refresh(rate)
        return rate

    async def update_rate(self, rate: RoomRate) -> RoomRate:
        await self._session.commit()
        await self._session.refresh(rate)
        return rate

    async def delete_rate(self, rate_id: int) -> None:
        await self._session.execute(delete(RoomRate).where(RoomRate.id == rate_id))
        await self._session.commit()
