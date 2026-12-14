from typing import Protocol

from app.core.exceptions import BadRequestException, BookingNotFoundException
from app.modules.bookings.models import Booking
from app.modules.bookings.repository import IBookingRepository
from app.modules.bookings.schemas import (
    ActiveBookingViewUpdate,
    NewBookingViewCreate,
    TwoGuestsBookingViewCreate,
)


class IBookingService(Protocol):
    """Интерфейс сервиса бронирований."""

    async def get_by_id(self, booking_id: int) -> Booking: ...
    async def get_all(
        self,
        client_id: int | None = None,
        status_id: int | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Booking]: ...
    async def create_via_new_view(self, data: NewBookingViewCreate) -> Booking: ...
    async def update_via_active_view(self, booking_id: int, data: ActiveBookingViewUpdate) -> Booking: ...
    async def delete_via_active_view(self, booking_id: int) -> None: ...
    async def create_via_two_guests_view(self, data: TwoGuestsBookingViewCreate) -> Booking: ...


class BookingService:
    """Сценарии работы с бронированиями через таблицу и обновляемые представления PostgreSQL."""

    def __init__(self, repo: IBookingRepository):
        self._repo = repo

    async def get_by_id(self, booking_id: int) -> Booking:
        booking = await self._repo.get_by_id(booking_id)
        if not booking:
            raise BookingNotFoundException(booking_id)
        return booking

    async def get_all(
        self,
        client_id: int | None = None,
        status_id: int | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Booking]:
        return await self._repo.get_all(client_id, status_id, skip, limit)

    async def create_via_new_view(self, data: NewBookingViewCreate) -> Booking:
        if data.check_in_date >= data.check_out_date:
            raise BadRequestException("Дата заезда должна быть раньше даты выезда")
        return await self._repo.create_via_new_view(data)

    async def update_via_active_view(self, booking_id: int, data: ActiveBookingViewUpdate) -> Booking:
        if not data.model_dump(exclude_none=True):
            raise BadRequestException("Не указано ни одного поля для обновления бронирования")
        updated_count = await self._repo.update_via_active_view(booking_id, data)
        if updated_count == 0:
            raise BookingNotFoundException(booking_id)
        return await self.get_by_id(booking_id)

    async def delete_via_active_view(self, booking_id: int) -> None:
        deleted_count = await self._repo.delete_via_active_view(booking_id)
        if deleted_count == 0:
            raise BookingNotFoundException(booking_id)

    async def create_via_two_guests_view(self, data: TwoGuestsBookingViewCreate) -> Booking:
        return await self._repo.create_via_two_guests_view(data)
