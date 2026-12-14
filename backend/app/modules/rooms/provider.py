from dishka import Provider, Scope, provide
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.rooms.repository import IRoomRepository, RoomRepository
from app.modules.rooms.service import IRoomService, RoomService


class RoomsProvider(Provider):
    """DI-провайдер модуля номеров."""

    @provide(scope=Scope.REQUEST, provides=IRoomRepository)
    async def get_room_repo(self, session: AsyncSession) -> IRoomRepository:
        return RoomRepository(session)

    @provide(scope=Scope.REQUEST, provides=IRoomService)
    async def get_room_service(self, repo: IRoomRepository) -> IRoomService:
        return RoomService(repo)
