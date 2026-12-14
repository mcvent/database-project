from datetime import date
from decimal import Decimal
from typing import Protocol

from app.core.exceptions import BadRequestException
from app.modules.search.repository import ISearchRepository
from app.modules.search.schemas import BookingSearchItem, ReviewSearchItem


class ISearchService(Protocol):
    """Интерфейс сервиса поисковых форм."""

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


class SearchService:
    """Сценарии поиска по соединённым таблицам предметной области и отзывам гостей."""

    def __init__(self, repo: ISearchRepository):
        self._repo = repo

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
        if check_in_from is not None and check_out_to is not None and check_in_from > check_out_to:
            raise BadRequestException("Дата начала периода заезда не может быть позже даты окончания периода выезда")
        return await self._repo.search_bookings(
            client_name=client_name,
            hotel_name=hotel_name,
            status_name=status_name,
            check_in_from=check_in_from,
            check_out_to=check_out_to,
            room_number=room_number,
            min_payment_amount=min_payment_amount,
            skip=skip,
            limit=limit,
        )

    async def search_reviews(self, query: str, skip: int = 0, limit: int = 100) -> list[ReviewSearchItem]:
        normalized_query = query.strip()
        if not normalized_query:
            raise BadRequestException("Поисковый запрос по отзывам не может быть пустым")
        return await self._repo.search_reviews(normalized_query, skip, limit)
