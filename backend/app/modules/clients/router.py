from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_current_user, require_admin
from app.api.schemas import CurrentUser
from app.modules.clients.schemas import ClientCreate, ClientResponse, ClientUpdate
from app.modules.clients.service import IClientService

router = APIRouter(prefix="/clients", tags=["Клиенты"])


@router.get("/", response_model=list[ClientResponse], summary="Список клиентов", description="Возвращает список клиентов гостиницы с пагинацией.")
@inject
async def get_clients(
    skip: int = Query(0, ge=0, description="Смещение выборки"),
    limit: int = Query(100, ge=1, le=1000, description="Максимальное число записей"),
    service: FromDishka[IClientService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> list[ClientResponse]:
    clients = await service.get_all(skip, limit)
    return [ClientResponse.model_validate(c) for c in clients]


@router.get("/{client_id}", response_model=ClientResponse, summary="Карточка клиента", description="Возвращает клиента по идентификатору.")
@inject
async def get_client_by_id(
    client_id: int,
    service: FromDishka[IClientService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> ClientResponse:
    client = await service.get_by_id(client_id)
    return ClientResponse.model_validate(client)


@router.post("/create", response_model=ClientResponse, status_code=status.HTTP_201_CREATED, summary="Создание клиента", description="Регистрирует нового клиента в базе гостиницы.")
@inject
async def create_client(
    data: ClientCreate,
    service: FromDishka[IClientService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> ClientResponse:
    client = await service.create(data)
    return ClientResponse.model_validate(client)


@router.patch("/{client_id}", response_model=ClientResponse, summary="Редактирование клиента", description="Обновляет контактные данные или паспортные сведения клиента.")
@inject
async def update_client(
    client_id: int,
    data: ClientUpdate,
    service: FromDishka[IClientService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> ClientResponse:
    client = await service.update(client_id, data)
    return ClientResponse.model_validate(client)


@router.delete("/{client_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Удаление клиента (администратор)", description="Удаляет клиента. Триггер базы данных запрещает удаление проживающего в отеле клиента.")
@inject
async def delete_client(
    client_id: int,
    service: FromDishka[IClientService] = None,
    _: CurrentUser = Depends(require_admin),
) -> None:
    await service.delete(client_id)
