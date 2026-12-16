from datetime import date
from decimal import Decimal
from typing import Protocol

from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.bookings.models import Booking
from app.modules.clients.models import Client
from app.modules.dictionaries.models import BookingStatus
from app.modules.hotels.models import Hotel
from app.modules.rooms.models import Room
from app.modules.room_types.models import RoomType
from app.modules.search.models import Review
from app.modules.search.schemas import BookingSearchItem, ReviewSearchItem
from app.modules.stays.models import Payment, Stay


class ISearchRepository(Protocol):
    """Интерфейс репозитория поисковых запросов."""

    async def search_bookings(
        self,
        client_name: str | None = None,
        hotel_name: str | None = None,
        status_name: str | None = None,
        check_in_from: date | None = None,
        check_out_to: date | None = None,
        room_number: str | None = None,
        min_payment_amount: Decimal | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[BookingSearchItem]: ...
    async def search_reviews(self, query: str, skip: int = 0, limit: int = 100) -> list[ReviewSearchItem]: ...


class SearchRepository:
    """Реализация поискового репозитория с соединениями таблиц и GIN-поиском по отзывам."""

    def __init__(self, session: AsyncSession):
        self._session = session

    async def search_bookings(
        self,
        client_name: str | None = None,
        hotel_name: str | None = None,
        status_name: str | None = None,
        check_in_from: date | None = None,
        check_out_to: date | None = None,
        room_number: str | None = None,
        min_payment_amount: Decimal | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[BookingSearchItem]:
        """Ищет бронирования по соединению клиентов, типов номеров, отелей, статусов, проживаний и платежей."""
        total_paid = func.coalesce(func.sum(Payment.amount), 0).label("total_paid")
        stmt = (
            select(
                Booking.id.label("booking_id"),
                Client.id.label("client_id"),
                Client.full_name.label("client_name"),
                Client.phone.label("client_phone"),
                Hotel.id.label("hotel_id"),
                Hotel.name.label("hotel_name"),
                RoomType.id.label("room_type_id"),
                RoomType.name.label("room_type_name"),
                BookingStatus.id.label("status_id"),
                BookingStatus.name.label("status_name"),
                Stay.id.label("stay_id"),
                Room.id.label("room_id"),
                Room.room_number.label("room_number"),
                Booking.check_in_date.label("check_in_date"),
                Booking.check_out_date.label("check_out_date"),
                Stay.actual_check_in.label("actual_check_in"),
                Stay.actual_check_out.label("actual_check_out"),
                total_paid,
            )
            .join(Client, Client.id == Booking.client_id)
            .join(RoomType, RoomType.id == Booking.room_type_id)
            .join(Hotel, Hotel.id == RoomType.hotel_id)
            .join(BookingStatus, BookingStatus.id == Booking.status_id)
            .outerjoin(Stay, Stay.booking_id == Booking.id)
            .outerjoin(Room, Room.id == Stay.room_id)
            .outerjoin(Payment, (Payment.booking_id == Booking.id) | (Payment.stay_id == Stay.id))
            .group_by(
                Booking.id,
                Client.id,
                Client.full_name,
                Client.phone,
                Hotel.id,
                Hotel.name,
                RoomType.id,
                RoomType.name,
                BookingStatus.id,
                BookingStatus.name,
                Stay.id,
                Room.id,
                Room.room_number,
            )
            .order_by(Booking.id.desc())
            .offset(skip)
            .limit(limit)
        )
        if client_name:
            stmt = stmt.where(Client.full_name.ilike(f"%{client_name}%"))
        if hotel_name:
            stmt = stmt.where(Hotel.name.ilike(f"%{hotel_name}%"))
        if status_name:
            stmt = stmt.where(BookingStatus.name.ilike(f"%{status_name}%"))
        if check_in_from is not None:
            stmt = stmt.where(Booking.check_in_date >= check_in_from)
        if check_out_to is not None:
            stmt = stmt.where(Booking.check_out_date <= check_out_to)
        if room_number:
            stmt = stmt.where(Room.room_number.ilike(f"%{room_number}%"))
        if min_payment_amount is not None:
            stmt = stmt.having(func.coalesce(func.sum(Payment.amount), 0) >= min_payment_amount)

        result = await self._session.execute(stmt)
        return [BookingSearchItem(**dict(row._mapping)) for row in result.all()]

    async def search_reviews(self, query: str, skip: int = 0, limit: int = 100) -> list[ReviewSearchItem]:
        """Выполняет полнотекстовый поиск по отзывам через to_tsvector и plainto_tsquery (GIN-индекс)."""
        ts_document = func.to_tsvector("russian", Review.text)
        ts_query = func.plainto_tsquery("russian", query)
        stmt = (
            select(
                Review.id.label("id"),
                Review.stay_id.label("stay_id"),
                Review.client_id.label("client_id"),
                Client.full_name.label("client_name"),
                Review.rating.label("rating"),
                Review.text.label("text"),
                Review.date.label("date"),
            )
            .join(Client, Client.id == Review.client_id)
            .where(ts_document.op("@@")(ts_query))
            .order_by(Review.date.desc(), Review.id.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self._session.execute(stmt)
        return [ReviewSearchItem(**dict(row._mapping)) for row in result.all()]

    # async def search_reviews(self, query: str, skip: int = 0, limit: int = 100) -> list[ReviewSearchItem]:
    #     """Выполняет полнотекстовый поиск по отзывам через to_tsvector и plainto_tsquery (GIN-индекс)."""
    #     stmt = text(f"""
    #                 SELECT r.id, r.stay_id, r.client_id, c.full_name AS client_name, r.rating, r.text, r.date
    #                 FROM reviews r
    #                 JOIN clients c ON c.id = r.client_id
    #                 WHERE to_tsvector('russian', r.text) @@ plainto_tsquery('russian', '{query}')
    #                 ORDER BY 7 DESC, 1 DESC
    #                 OFFSET {skip} LIMIT {limit}
    #             """)
    #     result = await self._session.execute(stmt)
    #     return [ReviewSearchItem(**dict(row._mapping)) for row in result.all()]




