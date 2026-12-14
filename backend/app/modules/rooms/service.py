from typing import Protocol

from app.core.exceptions import RoomNotFoundException
from app.modules.rooms.models import Room
from app.modules.rooms.repository import IRoomRepository
from app.modules.rooms.schemas import RoomCreate, RoomUpdate


class IRoomService(Protocol):
    """Интерфейс сервиса управления номерами."""

    async def create(self, data: RoomCreate) -> Room: ...
    async def get_by_id(self, room_id: int) -> Room: ...
    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Room]: ...
    async def update(self, room_id: int, data: RoomUpdate) -> Room: ...
    async def delete(self, room_id: int) -> None: ...


class RoomService:
    """Бизнес-сценарии приложения для работы с физическими номерами."""

    def __init__(self, repo: IRoomRepository):
        self._repo = repo

    async def create(self, data: RoomCreate) -> Room:
        room = Room(
            room_type_id=data.room_type_id,
            room_number=data.room_number,
            floor=data.floor,
            capacity=data.capacity,
            area=data.area,
        )
        return await self._repo.create(room)

    async def get_by_id(self, room_id: int) -> Room:
        room = await self._repo.get_by_id(room_id)
        if not room:
            raise RoomNotFoundException(room_id)
        return room

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Room]:
        return await self._repo.get_all(skip, limit)

    async def update(self, room_id: int, data: RoomUpdate) -> Room:
        room = await self.get_by_id(room_id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(room, field, value)
        return await self._repo.update(room)

    async def delete(self, room_id: int) -> None:
        await self.get_by_id(room_id)
        await self._repo.delete(room_id)
