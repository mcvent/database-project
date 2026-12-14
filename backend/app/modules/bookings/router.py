from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_current_user
from app.api.schemas import CurrentUser
from app.modules.bookings.schemas import (
    ActiveBookingViewUpdate,
    BookingResponse,
    NewBookingViewCreate,
    TwoGuestsBookingViewCreate,
)
from app.modules.bookings.service import IBookingService

router = APIRouter(prefix="/bookings", tags=["Бронирования и ввод через представления"])


@router.get(
    "/",
    response_model=list[BookingResponse],
    summary="Список бронирований",
    description="Возвращает список бронирований с фильтрацией по клиенту и статусу.",
)
@inject
async def get_bookings(
    client_id: int | None = Query(None, gt=0, description="Фильтр по идентификатору клиента"),
    status_id: int | None = Query(None, gt=0, description="Фильтр по идентификатору статуса бронирования"),
    skip: int = Query(0, ge=0, description="Смещение выборки"),
    limit: int = Query(100, ge=1, le=1000, description="Максимальное число записей"),
    service: FromDishka[IBookingService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> list[BookingResponse]:
    records = await service.get_all(client_id, status_id, skip, limit)
    return [BookingResponse.model_validate(r) for r in records]


@router.get(
    "/{booking_id}",
    response_model=BookingResponse,
    summary="Карточка бронирования",
    description="Возвращает бронирование по идентификатору.",
)
@inject
async def get_booking_by_id(
    booking_id: int,
    service: FromDishka[IBookingService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> BookingResponse:
    record = await service.get_by_id(booking_id)
    return BookingResponse.model_validate(record)


@router.post(
    "/create-via-view",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создание брони через view_new_booking",
    description="Вставляет строку в представление view_new_booking по паспорту клиента. Триггер INSTEAD OF INSERT находит клиента, создаёт бронь и автоматически регистрирует предоплату.",
)
@inject
async def create_booking_via_view(
    data: NewBookingViewCreate,
    service: FromDishka[IBookingService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> BookingResponse:
    record = await service.create_via_new_view(data)
    return BookingResponse.model_validate(record)


@router.patch(
    "/{booking_id}/via-view",
    response_model=BookingResponse,
    summary="Редактирование активной брони через view_active_bookings",
    description="Обновляет статус и число гостей через представление view_active_bookings. Триггер INSTEAD OF UPDATE запрещает менять клиента, а при переходе в статус отмены создаёт возврат предоплаты.",
)
@inject
async def update_booking_via_view(
    booking_id: int,
    data: ActiveBookingViewUpdate,
    service: FromDishka[IBookingService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> BookingResponse:
    record = await service.update_via_active_view(booking_id, data)
    return BookingResponse.model_validate(record)


@router.delete(
    "/{booking_id}/via-view",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Отмена активной брони через view_active_bookings",
    description="Выполняет DELETE по представлению view_active_bookings. Триггер INSTEAD OF DELETE переводит бронь в статус «Отменена заказчиком» и создаёт компенсирующий возврат предоплаты.",
)
@inject
async def delete_booking_via_view(
    booking_id: int,
    service: FromDishka[IBookingService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> None:
    await service.delete_via_active_view(booking_id)


@router.post(
    "/two-guests-via-view",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создание брони на двух гостей через view_local_2_guests",
    description="Вставляет бронь через представление view_local_2_guests с WITH CASCADED CHECK OPTION. База данных отклоняет строки, где число гостей не равно 2 или статус не «Ожидание приезда».",
)
@inject
async def create_two_guests_booking_via_view(
    data: TwoGuestsBookingViewCreate,
    service: FromDishka[IBookingService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> BookingResponse:
    record = await service.create_via_two_guests_view(data)
    return BookingResponse.model_validate(record)
