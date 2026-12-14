from dishka import Provider, Scope, provide
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.hotels.repository import HotelRepository, IHotelRepository
from app.modules.hotels.service import HotelService, IHotelService


class HotelsProvider(Provider):
    """DI-провайдер модуля гостиниц."""

    @provide(scope=Scope.REQUEST, provides=IHotelRepository)
    async def get_hotel_repo(self, session: AsyncSession) -> IHotelRepository:
        return HotelRepository(session)

    @provide(scope=Scope.REQUEST, provides=IHotelService)
    async def get_hotel_service(self, repo: IHotelRepository) -> IHotelService:
        return HotelService(repo)
