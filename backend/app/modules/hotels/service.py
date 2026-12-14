from typing import Protocol

from app.core.exceptions import HotelNotFoundException
from app.modules.hotels.models import Hotel
from app.modules.hotels.repository import IHotelRepository
from app.modules.hotels.schemas import HotelCreate, HotelUpdate


class IHotelService(Protocol):
    """Интерфейс сервиса управления гостиницами."""

    async def create(self, data: HotelCreate) -> Hotel: ...
    async def get_by_id(self, hotel_id: int) -> Hotel: ...
    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Hotel]: ...
    async def update(self, hotel_id: int, data: HotelUpdate) -> Hotel: ...
    async def delete(self, hotel_id: int) -> None: ...


class HotelService:
    """Бизнес-сценарии приложения для работы с гостиницами."""

    def __init__(self, repo: IHotelRepository):
        self._repo = repo

    async def create(self, data: HotelCreate) -> Hotel:
        hotel = Hotel(
            name=data.name,
            address=data.address,
            rating=data.rating,
            stars=data.stars,
        )
        return await self._repo.create(hotel)

    async def get_by_id(self, hotel_id: int) -> Hotel:
        hotel = await self._repo.get_by_id(hotel_id)
        if not hotel:
            raise HotelNotFoundException(hotel_id)
        return hotel

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Hotel]:
        return await self._repo.get_all(skip, limit)

    async def update(self, hotel_id: int, data: HotelUpdate) -> Hotel:
        hotel = await self.get_by_id(hotel_id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(hotel, field, value)
        return await self._repo.update(hotel)

    async def delete(self, hotel_id: int) -> None:
        await self.get_by_id(hotel_id)
        await self._repo.delete(hotel_id)
