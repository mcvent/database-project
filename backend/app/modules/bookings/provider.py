from dishka import Provider, Scope, provide
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.bookings.repository import BookingRepository, IBookingRepository
from app.modules.bookings.service import BookingService, IBookingService


class BookingsProvider(Provider):
    """DI-провайдер модуля бронирований."""

    @provide(scope=Scope.REQUEST, provides=IBookingRepository)
    async def get_booking_repo(self, session: AsyncSession) -> IBookingRepository:
        return BookingRepository(session)

    @provide(scope=Scope.REQUEST, provides=IBookingService)
    async def get_booking_service(self, repo: IBookingRepository) -> IBookingService:
        return BookingService(repo)
