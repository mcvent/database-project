from typing import Protocol

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.clients.models import Client


class IClientRepository(Protocol):
    """Интерфейс репозитория клиентов."""

    async def get_by_id(self, client_id: int) -> Client | None: ...
    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Client]: ...
    async def create(self, client: Client) -> Client: ...
    async def update(self, client: Client) -> Client: ...
    async def delete(self, client_id: int) -> None: ...


class ClientRepository:
    """Реализация репозитория клиентов на SQLAlchemy."""

    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, client_id: int) -> Client | None:
        result = await self._session.execute(select(Client).where(Client.id == client_id))
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Client]:
        result = await self._session.execute(
            select(Client).order_by(Client.id).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    async def create(self, client: Client) -> Client:
        self._session.add(client)
        await self._session.commit()
        await self._session.refresh(client)
        return client

    async def update(self, client: Client) -> Client:
        await self._session.commit()
        await self._session.refresh(client)
        return client

    async def delete(self, client_id: int) -> None:
        await self._session.execute(delete(Client).where(Client.id == client_id))
        await self._session.commit()
