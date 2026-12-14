from dishka import Provider, Scope, provide
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.services.repository import IServiceRepository, ServiceRepository
from app.modules.services.service import IServiceService, ServiceService


class ServicesProvider(Provider):
    """DI-провайдер модуля услуг и тарифов."""

    @provide(scope=Scope.REQUEST, provides=IServiceRepository)
    async def get_service_repo(self, session: AsyncSession) -> IServiceRepository:
        return ServiceRepository(session)

    @provide(scope=Scope.REQUEST, provides=IServiceService)
    async def get_service_service(self, repo: IServiceRepository) -> IServiceService:
        return ServiceService(repo)
