from typing import Protocol

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.rooms.models import Room


class IRoomRepository(Protocol):
    """Интерфейс репозитория физических номеров."""

    async def get_by_id(self, room_id: int) -> Room | None: ...
    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Room]: ...
    async def create(self, room: Room) -> Room: ...
    async def update(self, room: Room) -> Room: ...
    async def delete(self, room_id: int) -> None: ...


class RoomRepository:
    """Реализация репозитория номеров на SQLAlchemy."""

    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, room_id: int) -> Room | None:
        result = await self._session.execute(select(Room).where(Room.id == room_id))
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Room]:
        result = await self._session.execute(
            select(Room).order_by(Room.room_number).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    async def create(self, room: Room) -> Room:
        self._session.add(room)
        await self._session.commit()
        await self._session.refresh(room)
        return room

    async def update(self, room: Room) -> Room:
        await self._session.commit()
        await self._session.refresh(room)
        return room

    async def delete(self, room_id: int) -> None:
        await self._session.execute(delete(Room).where(Room.id == room_id))
        await self._session.commit()
