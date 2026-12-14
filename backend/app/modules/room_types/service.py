from typing import Protocol

from app.core.exceptions import (
    InvalidRatePeriodException,
    RoomRateNotFoundException,
    RoomTypeNotFoundException,
)
from app.modules.room_types.models import RoomRate, RoomType
from app.modules.room_types.repository import IRoomTypeRepository
from app.modules.room_types.schemas import (
    RoomRateCreate,
    RoomRateUpdate,
    RoomTypeCreate,
    RoomTypeUpdate,
)


class IRoomTypeService(Protocol):
    """Интерфейс сервиса типов номеров и тарифов на проживание."""

    async def create(self, data: RoomTypeCreate) -> RoomType: ...
    async def get_by_id(self, room_type_id: int) -> RoomType: ...
    async def get_details(self, room_type_id: int) -> RoomType: ...
    async def get_all(self, skip: int = 0, limit: int = 100) -> list[RoomType]: ...
    async def update(self, room_type_id: int, data: RoomTypeUpdate) -> RoomType: ...
    async def delete(self, room_type_id: int) -> None: ...
    async def create_rate(self, data: RoomRateCreate) -> RoomRate: ...
    async def update_rate(self, rate_id: int, data: RoomRateUpdate) -> RoomRate: ...
    async def delete_rate(self, rate_id: int) -> None: ...


class RoomTypeService:
    """Бизнес-сценарии приложения для работы с типами номеров и тарифами."""

    def __init__(self, repo: IRoomTypeRepository):
        self._repo = repo

    async def create(self, data: RoomTypeCreate) -> RoomType:
        room_type = RoomType(hotel_id=data.hotel_id, name=data.name, description=data.description)
        return await self._repo.create(room_type)

    async def get_by_id(self, room_type_id: int) -> RoomType:
        room_type = await self._repo.get_by_id(room_type_id)
        if not room_type:
            raise RoomTypeNotFoundException(room_type_id)
        return room_type

    async def get_details(self, room_type_id: int) -> RoomType:
        room_type = await self._repo.get_details(room_type_id)
        if not room_type:
            raise RoomTypeNotFoundException(room_type_id)
        return room_type

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[RoomType]:
        return await self._repo.get_all(skip, limit)

    async def update(self, room_type_id: int, data: RoomTypeUpdate) -> RoomType:
        room_type = await self.get_by_id(room_type_id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(room_type, field, value)
        return await self._repo.update(room_type)

    async def delete(self, room_type_id: int) -> None:
        await self.get_by_id(room_type_id)
        await self._repo.delete(room_type_id)

    async def create_rate(self, data: RoomRateCreate) -> RoomRate:
        rate = RoomRate(
            room_type_id=data.room_type_id,
            start_date=data.start_date,
            end_date=data.end_date,
            price_per_night=data.price_per_night,
        )
        return await self._repo.create_rate(rate)

    async def update_rate(self, rate_id: int, data: RoomRateUpdate) -> RoomRate:
        rate = await self._repo.get_rate_by_id(rate_id)
        if not rate:
            raise RoomRateNotFoundException(rate_id)
        values = data.model_dump(exclude_unset=True)
        start_date = values.get("start_date", rate.start_date)
        end_date = values.get("end_date", rate.end_date)
        if start_date >= end_date:
            raise InvalidRatePeriodException()
        for field, value in values.items():
            setattr(rate, field, value)
        return await self._repo.update_rate(rate)

    async def delete_rate(self, rate_id: int) -> None:
        rate = await self._repo.get_rate_by_id(rate_id)
        if not rate:
            raise RoomRateNotFoundException(rate_id)
        await self._repo.delete_rate(rate_id)
