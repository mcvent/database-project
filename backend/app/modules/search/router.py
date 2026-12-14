from datetime import date
from decimal import Decimal

from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, Depends, Query

from app.api.deps import get_current_user
from app.api.schemas import CurrentUser
from app.modules.search.schemas import BookingSearchItem, ReviewSearchItem
from app.modules.search.service import ISearchService

router = APIRouter(prefix="/search", tags=["Поиск по базе данных"])


@router.get(
    "/",
    response_model=list[BookingSearchItem],
    summary="Поиск бронирований по соединённым таблицам",
    description="Ищет карточки «Клиент — Бронь — Тип номера — Отель — Статус — Проживание» по частичному совпадению ФИО, названия отеля, статуса, периоду дат, номеру комнаты и минимальной сумме оплат.",
)
@inject
async def search_bookings(
    client_name: str | None = Query(None, min_length=1, description="ФИО клиента или его часть"),
    hotel_name: str | None = Query(None, min_length=1, description="Название гостиницы или его часть"),
    status_name: str | None = Query(None, min_length=1, description="Название статуса бронирования или его часть"),
    check_in_from: date | None = Query(None, description="Начало периода поиска по плановой дате заезда"),
    check_out_to: date | None = Query(None, description="Окончание периода поиска по плановой дате выезда"),
    room_number: str | None = Query(None, min_length=1, description="Номер комнаты или его часть"),
    min_payment_amount: Decimal | None = Query(None, ge=0, description="Минимальная суммарная сумма платежей и предоплат"),
    skip: int = Query(0, ge=0, description="Смещение выборки"),
    limit: int = Query(100, ge=1, le=1000, description="Максимальное число записей"),
    service: FromDishka[ISearchService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> list[BookingSearchItem]:
    return await service.search_bookings(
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


@router.get(
    "/reviews",
    response_model=list[ReviewSearchItem],
    summary="Полнотекстовый поиск по отзывам гостей",
    description="Ищет отзывы по русскоязычному тексту с использованием to_tsvector и plainto_tsquery через GIN-индекс idx_reviews_gin.",
)
@inject
async def search_reviews(
    query: str = Query(..., min_length=1, description="Поисковое слово или фраза на русском языке"),
    skip: int = Query(0, ge=0, description="Смещение выборки"),
    limit: int = Query(100, ge=1, le=1000, description="Максимальное число записей"),
    service: FromDishka[ISearchService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> list[ReviewSearchItem]:
    return await service.search_reviews(query, skip, limit)
