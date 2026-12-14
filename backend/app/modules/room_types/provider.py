from dishka import Provider, Scope, provide
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.room_types.repository import IRoomTypeRepository, RoomTypeRepository
from app.modules.room_types.service import IRoomTypeService, RoomTypeService


class RoomTypesProvider(Provider):
    """DI-провайдер модуля типов номеров и тарифов."""

    @provide(scope=Scope.REQUEST, provides=IRoomTypeRepository)
    async def get_room_type_repo(self, session: AsyncSession) -> IRoomTypeRepository:
        return RoomTypeRepository(session)

    @provide(scope=Scope.REQUEST, provides=IRoomTypeService)
    async def get_room_type_service(self, repo: IRoomTypeRepository) -> IRoomTypeService:
        return RoomTypeService(repo)
