from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_current_user, require_admin
from app.api.schemas import CurrentUser
from app.modules.rooms.schemas import RoomCreate, RoomResponse, RoomUpdate
from app.modules.rooms.service import IRoomService

router = APIRouter(prefix="/rooms", tags=["Номера гостиницы"])


@router.get("/", response_model=list[RoomResponse], summary="Список номеров", description="Возвращает список физических номеров с пагинацией.")
@inject
async def get_rooms(
    skip: int = Query(0, ge=0, description="Смещение выборки"),
    limit: int = Query(100, ge=1, le=1000, description="Максимальное число записей"),
    service: FromDishka[IRoomService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> list[RoomResponse]:
    rooms = await service.get_all(skip, limit)
    return [RoomResponse.model_validate(r) for r in rooms]


@router.get("/{room_id}", response_model=RoomResponse, summary="Карточка номера", description="Возвращает номер по идентификатору.")
@inject
async def get_room_by_id(
    room_id: int,
    service: FromDishka[IRoomService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> RoomResponse:
    room = await service.get_by_id(room_id)
    return RoomResponse.model_validate(room)


@router.post("/create", response_model=RoomResponse, status_code=status.HTTP_201_CREATED, summary="Создание номера (администратор)", description="Добавляет физический номер выбранного типа.")
@inject
async def create_room(
    data: RoomCreate,
    service: FromDishka[IRoomService] = None,
    _: CurrentUser = Depends(require_admin),
) -> RoomResponse:
    room = await service.create(data)
    return RoomResponse.model_validate(room)


@router.patch("/{room_id}", response_model=RoomResponse, summary="Редактирование номера (администратор)", description="Обновляет параметры номера: тип, вместимость, этаж или площадь.")
@inject
async def update_room(
    room_id: int,
    data: RoomUpdate,
    service: FromDishka[IRoomService] = None,
    _: CurrentUser = Depends(require_admin),
) -> RoomResponse:
    room = await service.update(room_id, data)
    return RoomResponse.model_validate(room)


@router.delete("/{room_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Удаление номера (администратор)", description="Удаляет номер. Триггер базы данных запрещает удаление номера с историей проживаний.")
@inject
async def delete_room(
    room_id: int,
    service: FromDishka[IRoomService] = None,
    _: CurrentUser = Depends(require_admin),
) -> None:
    await service.delete(room_id)
