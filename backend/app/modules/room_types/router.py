from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_current_user, require_admin
from app.api.schemas import CurrentUser
from app.modules.room_types.schemas import (
    RoomRateCreate,
    RoomRateFullResponse,
    RoomRateResponse,
    RoomRateUpdate,
    RoomRateUserResponse,
    RoomTypeAdminResponse,
    RoomTypeCreate,
    RoomTypeDetailsResponse,
    RoomTypeResponse,
    RoomTypeUpdate,
    RoomTypeUserResponse,
)
from app.modules.room_types.service import IRoomTypeService

router = APIRouter(prefix="/room-types", tags=["Типы номеров и тарифы на проживание"])


@router.get("/", response_model=list[RoomTypeResponse], summary="Список типов номеров", description="Возвращает типы номеров с пагинацией с учётом роли пользователя.")
@inject
async def get_room_types(
    skip: int = Query(0, ge=0, description="Смещение выборки"),
    limit: int = Query(100, ge=1, le=1000, description="Максимальное число записей"),
    service: FromDishka[IRoomTypeService] = None,
    current_user: CurrentUser = Depends(get_current_user),
) -> list[RoomTypeResponse]:
    records = await service.get_all(skip, limit)
    if current_user.role == "admin":
        return [RoomTypeAdminResponse.model_validate(r) for r in records]
    return [RoomTypeUserResponse.model_validate(r) for r in records]


@router.get("/{room_type_id}/details", response_model=RoomTypeDetailsResponse, summary="Тип номера с номерами и тарифами", description="Мастер-детальная форма: возвращает тип номера, список его физических номеров и историю тарифов.")
@inject
async def get_room_type_details(
    room_type_id: int,
    service: FromDishka[IRoomTypeService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> RoomTypeDetailsResponse:
    room_type = await service.get_details(room_type_id)
    return RoomTypeDetailsResponse.model_validate(room_type)


@router.get("/{room_type_id}", response_model=RoomTypeResponse, summary="Карточка типа номера", description="Возвращает тип номера по идентификатору с учётом роли пользователя.")
@inject
async def get_room_type_by_id(
    room_type_id: int,
    service: FromDishka[IRoomTypeService] = None,
    current_user: CurrentUser = Depends(get_current_user),
) -> RoomTypeResponse:
    record = await service.get_by_id(room_type_id)
    if current_user.role == "admin":
        return RoomTypeAdminResponse.model_validate(record)
    return RoomTypeUserResponse.model_validate(record)


@router.post("/create", response_model=RoomTypeAdminResponse, status_code=status.HTTP_201_CREATED, summary="Создание типа номера (администратор)", description="Добавляет тип номера для выбранной гостиницы.")
@inject
async def create_room_type(
    data: RoomTypeCreate,
    service: FromDishka[IRoomTypeService] = None,
    _: CurrentUser = Depends(require_admin),
) -> RoomTypeAdminResponse:
    record = await service.create(data)
    return RoomTypeAdminResponse.model_validate(record)


@router.patch("/{room_type_id}", response_model=RoomTypeAdminResponse, summary="Редактирование типа номера (администратор)", description="Обновляет название, описание или гостиницу типа номера.")
@inject
async def update_room_type(
    room_type_id: int,
    data: RoomTypeUpdate,
    service: FromDishka[IRoomTypeService] = None,
    _: CurrentUser = Depends(require_admin),
) -> RoomTypeAdminResponse:
    record = await service.update(room_type_id, data)
    return RoomTypeAdminResponse.model_validate(record)


@router.delete("/{room_type_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Удаление типа номера (администратор)", description="Удаляет тип номера и его тарифы. Если по типу есть номера или брони, удаление блокируется базой данных.")
@inject
async def delete_room_type(
    room_type_id: int,
    service: FromDishka[IRoomTypeService] = None,
    _: CurrentUser = Depends(require_admin),
) -> None:
    await service.delete(room_type_id)


@router.post("/rates/create", response_model=RoomRateResponse, status_code=status.HTTP_201_CREATED, summary="Создание тарифа на проживание (администратор)", description="Добавляет тариф для типа номера. Дата начала должна быть раньше даты окончания.")
@inject
async def create_room_rate(
    data: RoomRateCreate,
    service: FromDishka[IRoomTypeService] = None,
    _: CurrentUser = Depends(require_admin),
) -> RoomRateResponse:
    record = await service.create_rate(data)
    return RoomRateResponse.model_validate(record)


@router.patch("/rates/{rate_id}", response_model=RoomRateResponse, summary="Редактирование тарифа на проживание (администратор)", description="Обновляет период действия или цену тарифа на проживание.")
@inject
async def update_room_rate(
    rate_id: int,
    data: RoomRateUpdate,
    service: FromDishka[IRoomTypeService] = None,
    _: CurrentUser = Depends(require_admin),
) -> RoomRateResponse:
    record = await service.update_rate(rate_id, data)
    return RoomRateResponse.model_validate(record)


@router.delete("/rates/{rate_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Удаление тарифа на проживание (администратор)", description="Удаляет выбранный тариф на проживание.")
@inject
async def delete_room_rate(
    rate_id: int,
    service: FromDishka[IRoomTypeService] = None,
    _: CurrentUser = Depends(require_admin),
) -> None:
    await service.delete_rate(rate_id)
