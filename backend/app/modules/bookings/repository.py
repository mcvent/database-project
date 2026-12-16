from typing import Protocol

from sqlalchemy import delete, insert, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.bookings.models import (
    Booking,
    active_bookings_view,
    local_2_guests_view,
    new_booking_view,
)
from app.modules.bookings.schemas import (
    ActiveBookingViewUpdate,
    NewBookingViewCreate,
    TwoGuestsBookingViewCreate,
)
from app.modules.clients.models import Client


class IBookingRepository(Protocol):
    """Интерфейс репозитория бронирований и обновляемых представлений."""

    async def get_by_id(self, booking_id: int) -> Booking | None: ...
    async def get_all(
        self,
        client_id: int | None = None,
        status_id: int | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Booking]: ...
    async def create_via_new_view(self, data: NewBookingViewCreate) -> Booking: ...
    async def update_via_active_view(self, booking_id: int, data: ActiveBookingViewUpdate) -> int: ...
    async def delete_via_active_view(self, booking_id: int) -> int: ...
    async def create_via_two_guests_view(self, data: TwoGuestsBookingViewCreate) -> Booking: ...


class BookingRepository:
    """Реализация репозитория бронирований: запись выполняется через представления средствами БД."""

    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, booking_id: int) -> Booking | None:
        result = await self._session.execute(select(Booking).where(Booking.id == booking_id))
        return result.scalar_one_or_none()

    async def get_all(
        self,
        client_id: int | None = None,
        status_id: int | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Booking]:
        query = select(Booking)
        if client_id is not None:
            query = query.where(Booking.client_id == client_id)
        if status_id is not None:
            query = query.where(Booking.status_id == status_id)
        result = await self._session.execute(
            query.order_by(Booking.id.desc()).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    async def create_via_new_view(self, data: NewBookingViewCreate) -> Booking:
        """Вставляет бронь в view_new_booking: триггер INSTEAD OF INSERT находит клиента по паспорту."""
        await self._session.execute(
            insert(new_booking_view).values(
                client_passport=data.client_passport,
                room_type_id=data.room_type_id,
                status_id=data.status_id,
                employee_id=data.employee_id,
                check_in_date=data.check_in_date,
                check_out_date=data.check_out_date,
                guests_count=data.guests_count,
                prepayment=data.prepayment,
            )
        )
        result = await self._session.execute(
            select(Booking)
            .join(Client, Client.id == Booking.client_id)
            .where(
                Client.passport == data.client_passport,
                Booking.room_type_id == data.room_type_id,
                Booking.check_in_date == data.check_in_date,
                Booking.check_out_date == data.check_out_date,
            )
            .order_by(Booking.id.desc())
            .limit(1)
        )
        booking = result.scalar_one()
        await self._session.commit()
        return booking

    async def update_via_active_view(self, booking_id: int, data: ActiveBookingViewUpdate) -> int:
        """Обновляет активную бронь через view_active_bookings: триггер защищает клиента от смены."""
        values = data.model_dump(exclude_none=True)
        result = await self._session.execute(
            update(active_bookings_view)
            .where(active_bookings_view.c.id == booking_id)
            .values(**values)
        )
        await self._session.commit()
        return result.rowcount

    async def delete_via_active_view(self, booking_id: int) -> int:
        """Удаляет строку из view_active_bookings: триггер INSTEAD OF DELETE мягко отменяет бронь."""
        result = await self._session.execute(
            delete(active_bookings_view).where(active_bookings_view.c.id == booking_id)
        )
        await self._session.commit()
        return result.rowcount

    async def create_via_two_guests_view(self, data: TwoGuestsBookingViewCreate) -> Booking:
        """Вставляет бронь в view_local_2_guests, где действует WITH CASCADED CHECK OPTION."""
        result = await self._session.execute(
            insert(local_2_guests_view)
            .values(
                client_id=data.client_id,
                room_type_id=data.room_type_id,
                status_id=data.status_id,
                employee_id=data.employee_id,
                check_in_date=data.check_in_date,
                check_out_date=data.check_out_date,
                guests_count=data.guests_count,
                prepayment=data.prepayment,
            )
            .returning(local_2_guests_view.c.id)
        )
        booking_id = result.scalar_one()
        await self._session.commit()
        booking = await self.get_by_id(booking_id)
        if booking is None:
            raise RuntimeError("Созданная бронь не найдена в базовой таблице bookings")
        return booking
