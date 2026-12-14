from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_current_user, require_admin
from app.api.schemas import CurrentUser
from app.modules.hotels.schemas import (
    HotelAdminResponse,
    HotelCreate,
    HotelResponse,
    HotelUpdate,
    HotelUserResponse,
)
from app.modules.hotels.service import IHotelService

router = APIRouter(prefix="/hotels", tags=["Справочник гостиниц"])


@router.get(
    "/",
    response_model=list[HotelResponse],
    summary="Список гостиниц",
    description="Возвращает список гостиниц с пагинацией. Администратор видит все поля, сотрудник — только рабочие.",
)
@inject
async def get_hotels(
    skip: int = Query(0, ge=0, description="Смещение выборки"),
    limit: int = Query(100, ge=1, le=1000, description="Максимальное число записей"),
    service: FromDishka[IHotelService] = None,
    current_user: CurrentUser = Depends(get_current_user),
) -> list[HotelResponse]:
    hotels = await service.get_all(skip, limit)
    if current_user.role == "admin":
        return [HotelAdminResponse.model_validate(h) for h in hotels]
    return [HotelUserResponse.model_validate(h) for h in hotels]


@router.get(
    "/{hotel_id}",
    response_model=HotelResponse,
    summary="Карточка гостиницы",
    description="Возвращает гостиницу по идентификатору с учётом роли пользователя.",
)
@inject
async def get_hotel_by_id(
    hotel_id: int,
    service: FromDishka[IHotelService] = None,
    current_user: CurrentUser = Depends(get_current_user),
) -> HotelResponse:
    hotel = await service.get_by_id(hotel_id)
    if current_user.role == "admin":
        return HotelAdminResponse.model_validate(hotel)
    return HotelUserResponse.model_validate(hotel)


@router.post(
    "/create",
    response_model=HotelAdminResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создание гостиницы (администратор)",
    description="Добавляет новую гостиницу в справочник. Доступно только администратору.",
)
@inject
async def create_hotel(
    data: HotelCreate,
    service: FromDishka[IHotelService] = None,
    _: CurrentUser = Depends(require_admin),
) -> HotelAdminResponse:
    hotel = await service.create(data)
    return HotelAdminResponse.model_validate(hotel)


@router.patch(
    "/{hotel_id}",
    response_model=HotelAdminResponse,
    summary="Редактирование гостиницы (администратор)",
    description="Обновляет переданные поля гостиницы. Доступно только администратору.",
)
@inject
async def update_hotel(
    hotel_id: int,
    data: HotelUpdate,
    service: FromDishka[IHotelService] = None,
    _: CurrentUser = Depends(require_admin),
) -> HotelAdminResponse:
    hotel = await service.update(hotel_id, data)
    return HotelAdminResponse.model_validate(hotel)


@router.delete(
    "/{hotel_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удаление гостиницы (администратор)",
    description="Удаляет гостиницу. При наличии сотрудников операция будет отклонена базой данных.",
)
@inject
async def delete_hotel(
    hotel_id: int,
    service: FromDishka[IHotelService] = None,
    _: CurrentUser = Depends(require_admin),
) -> None:
    await service.delete(hotel_id)
