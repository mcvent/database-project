from dishka import Provider, Scope, provide
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.clients.repository import ClientRepository, IClientRepository
from app.modules.clients.service import ClientService, IClientService


class ClientsProvider(Provider):
    """DI-провайдер модуля клиентов."""

    @provide(scope=Scope.REQUEST, provides=IClientRepository)
    async def get_client_repo(self, session: AsyncSession) -> IClientRepository:
        return ClientRepository(session)

    @provide(scope=Scope.REQUEST, provides=IClientService)
    async def get_client_service(self, repo: IClientRepository) -> IClientService:
        return ClientService(repo)
