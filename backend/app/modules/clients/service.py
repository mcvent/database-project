from typing import Protocol

from app.core.exceptions import ClientNotFoundException
from app.modules.clients.models import Client
from app.modules.clients.repository import IClientRepository
from app.modules.clients.schemas import ClientCreate, ClientUpdate


class IClientService(Protocol):
    """Интерфейс сервиса управления клиентами."""

    async def create(self, data: ClientCreate) -> Client: ...
    async def get_by_id(self, client_id: int) -> Client: ...
    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Client]: ...
    async def update(self, client_id: int, data: ClientUpdate) -> Client: ...
    async def delete(self, client_id: int) -> None: ...


class ClientService:
    """Бизнес-сценарии приложения для работы с клиентами."""

    def __init__(self, repo: IClientRepository):
        self._repo = repo

    async def create(self, data: ClientCreate) -> Client:
        client = Client(
            full_name=data.full_name,
            phone=data.phone,
            passport=data.passport,
            email=str(data.email) if data.email is not None else None,
            birth_date=data.birth_date,
        )
        return await self._repo.create(client)

    async def get_by_id(self, client_id: int) -> Client:
        client = await self._repo.get_by_id(client_id)
        if not client:
            raise ClientNotFoundException(client_id)
        return client

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Client]:
        return await self._repo.get_all(skip, limit)

    async def update(self, client_id: int, data: ClientUpdate) -> Client:
        client = await self.get_by_id(client_id)
        values = data.model_dump(exclude_unset=True)
        if "email" in values and values["email"] is not None:
            values["email"] = str(values["email"])
        for field, value in values.items():
            setattr(client, field, value)
        return await self._repo.update(client)

    async def delete(self, client_id: int) -> None:
        await self.get_by_id(client_id)
        await self._repo.delete(client_id)
