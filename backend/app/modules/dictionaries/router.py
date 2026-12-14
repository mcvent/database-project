from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_current_user, require_admin
from app.api.schemas import CurrentUser
from app.modules.dictionaries.schemas import (
    DictionaryAdminResponse,
    DictionaryResponse,
    DictionaryUserResponse,
    NameDictionaryCreate,
    NameDictionaryUpdate,
    PaymentTypeAdminResponse,
    PaymentTypeCreate,
    PaymentTypeResponse,
    PaymentTypeUpdate,
    PaymentTypeUserResponse,
)
from app.modules.dictionaries.service import (
    IBookingStatusService,
    IPaymentTypeService,
    IPositionService,
)

statuses_router = APIRouter(prefix="/booking-statuses", tags=["Справочник статусов бронирования"])
payment_types_router = APIRouter(prefix="/payment-types", tags=["Справочник способов оплаты"])
positions_router = APIRouter(prefix="/positions", tags=["Справочник должностей"])


@statuses_router.get("/", response_model=list[DictionaryResponse], summary="Список статусов бронирования", description="Возвращает статусы бронирования. Администратор видит идентификаторы, сотрудник — только названия.")
@inject
async def get_booking_statuses(
    skip: int = Query(0, ge=0, description="Смещение выборки"),
    limit: int = Query(100, ge=1, le=1000, description="Максимальное число записей"),
    service: FromDishka[IBookingStatusService] = None,
    current_user: CurrentUser = Depends(get_current_user),
) -> list[DictionaryResponse]:
    records = await service.get_all(skip, limit)
    if current_user.role == "admin":
        return [DictionaryAdminResponse.model_validate(r) for r in records]
    return [DictionaryUserResponse.model_validate(r) for r in records]


@statuses_router.get("/{status_id}", response_model=DictionaryResponse, summary="Карточка статуса бронирования", description="Возвращает статус по идентификатору с учётом роли пользователя.")
@inject
async def get_booking_status_by_id(
    status_id: int,
    service: FromDishka[IBookingStatusService] = None,
    current_user: CurrentUser = Depends(get_current_user),
) -> DictionaryResponse:
    record = await service.get_by_id(status_id)
    if current_user.role == "admin":
        return DictionaryAdminResponse.model_validate(record)
    return DictionaryUserResponse.model_validate(record)


@statuses_router.post("/create", response_model=DictionaryAdminResponse, status_code=status.HTTP_201_CREATED, summary="Создание статуса (администратор)", description="Добавляет новый статус бронирования.")
@inject
async def create_booking_status(
    data: NameDictionaryCreate,
    service: FromDishka[IBookingStatusService] = None,
    _: CurrentUser = Depends(require_admin),
) -> DictionaryAdminResponse:
    record = await service.create(data)
    return DictionaryAdminResponse.model_validate(record)


@statuses_router.patch("/{status_id}", response_model=DictionaryAdminResponse, summary="Редактирование статуса (администратор)", description="Изменяет название статуса. Не переименовывайте системный статус «Отменена заказчиком», от него зависит триггер возврата предоплаты.")
@inject
async def update_booking_status(
    status_id: int,
    data: NameDictionaryUpdate,
    service: FromDishka[IBookingStatusService] = None,
    _: CurrentUser = Depends(require_admin),
) -> DictionaryAdminResponse:
    record = await service.update(status_id, data)
    return DictionaryAdminResponse.model_validate(record)


@statuses_router.delete("/{status_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Удаление статуса (администратор)", description="Удаляет статус, если на него нет ссылок из бронирований.")
@inject
async def delete_booking_status(
    status_id: int,
    service: FromDishka[IBookingStatusService] = None,
    _: CurrentUser = Depends(require_admin),
) -> None:
    await service.delete(status_id)


@payment_types_router.get("/", response_model=list[PaymentTypeResponse], summary="Список способов оплаты", description="Возвращает способы оплаты. Комиссия видна только администратору.")
@inject
async def get_payment_types(
    skip: int = Query(0, ge=0, description="Смещение выборки"),
    limit: int = Query(100, ge=1, le=1000, description="Максимальное число записей"),
    service: FromDishka[IPaymentTypeService] = None,
    current_user: CurrentUser = Depends(get_current_user),
) -> list[PaymentTypeResponse]:
    records = await service.get_all(skip, limit)
    if current_user.role == "admin":
        return [PaymentTypeAdminResponse.model_validate(r) for r in records]
    return [PaymentTypeUserResponse.model_validate(r) for r in records]


@payment_types_router.get("/{payment_type_id}", response_model=PaymentTypeResponse, summary="Карточка способа оплаты", description="Возвращает способ оплаты по идентификатору. Комиссия доступна только администратору.")
@inject
async def get_payment_type_by_id(
    payment_type_id: int,
    service: FromDishka[IPaymentTypeService] = None,
    current_user: CurrentUser = Depends(get_current_user),
) -> PaymentTypeResponse:
    record = await service.get_by_id(payment_type_id)
    if current_user.role == "admin":
        return PaymentTypeAdminResponse.model_validate(record)
    return PaymentTypeUserResponse.model_validate(record)


@payment_types_router.post("/create", response_model=PaymentTypeAdminResponse, status_code=status.HTTP_201_CREATED, summary="Создание способа оплаты (администратор)", description="Добавляет способ оплаты с указанием комиссии.")
@inject
async def create_payment_type(
    data: PaymentTypeCreate,
    service: FromDishka[IPaymentTypeService] = None,
    _: CurrentUser = Depends(require_admin),
) -> PaymentTypeAdminResponse:
    record = await service.create(data)
    return PaymentTypeAdminResponse.model_validate(record)


@payment_types_router.patch("/{payment_type_id}", response_model=PaymentTypeAdminResponse, summary="Редактирование способа оплаты (администратор)", description="Изменяет название или комиссию способа оплаты.")
@inject
async def update_payment_type(
    payment_type_id: int,
    data: PaymentTypeUpdate,
    service: FromDishka[IPaymentTypeService] = None,
    _: CurrentUser = Depends(require_admin),
) -> PaymentTypeAdminResponse:
    record = await service.update(payment_type_id, data)
    return PaymentTypeAdminResponse.model_validate(record)


@payment_types_router.delete("/{payment_type_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Удаление способа оплаты (администратор)", description="Удаляет способ оплаты, если по нему нет платежей.")
@inject
async def delete_payment_type(
    payment_type_id: int,
    service: FromDishka[IPaymentTypeService] = None,
    _: CurrentUser = Depends(require_admin),
) -> None:
    await service.delete(payment_type_id)


@positions_router.get("/", response_model=list[DictionaryResponse], summary="Список должностей", description="Возвращает список должностей сотрудников с учётом роли пользователя.")
@inject
async def get_positions(
    skip: int = Query(0, ge=0, description="Смещение выборки"),
    limit: int = Query(100, ge=1, le=1000, description="Максимальное число записей"),
    service: FromDishka[IPositionService] = None,
    current_user: CurrentUser = Depends(get_current_user),
) -> list[DictionaryResponse]:
    records = await service.get_all(skip, limit)
    if current_user.role == "admin":
        return [DictionaryAdminResponse.model_validate(r) for r in records]
    return [DictionaryUserResponse.model_validate(r) for r in records]


@positions_router.get("/{position_id}", response_model=DictionaryResponse, summary="Карточка должности", description="Возвращает должность по идентификатору с учётом роли пользователя.")
@inject
async def get_position_by_id(
    position_id: int,
    service: FromDishka[IPositionService] = None,
    current_user: CurrentUser = Depends(get_current_user),
) -> DictionaryResponse:
    record = await service.get_by_id(position_id)
    if current_user.role == "admin":
        return DictionaryAdminResponse.model_validate(record)
    return DictionaryUserResponse.model_validate(record)


@positions_router.post("/create", response_model=DictionaryAdminResponse, status_code=status.HTTP_201_CREATED, summary="Создание должности (администратор)", description="Добавляет новую должность в справочник.")
@inject
async def create_position(
    data: NameDictionaryCreate,
    service: FromDishka[IPositionService] = None,
    _: CurrentUser = Depends(require_admin),
) -> DictionaryAdminResponse:
    record = await service.create(data)
    return DictionaryAdminResponse.model_validate(record)


@positions_router.patch("/{position_id}", response_model=DictionaryAdminResponse, summary="Редактирование должности (администратор)", description="Изменяет название должности.")
@inject
async def update_position(
    position_id: int,
    data: NameDictionaryUpdate,
    service: FromDishka[IPositionService] = None,
    _: CurrentUser = Depends(require_admin),
) -> DictionaryAdminResponse:
    record = await service.update(position_id, data)
    return DictionaryAdminResponse.model_validate(record)


@positions_router.delete("/{position_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Удаление должности (администратор)", description="Удаляет должность, если она не назначена ни одному сотруднику.")
@inject
async def delete_position(
    position_id: int,
    service: FromDishka[IPositionService] = None,
    _: CurrentUser = Depends(require_admin),
) -> None:
    await service.delete(position_id)
