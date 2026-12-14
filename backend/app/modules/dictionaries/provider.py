from dishka import Provider, Scope, provide
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.dictionaries.models import BookingStatus, PaymentType, Position
from app.modules.dictionaries.repository import (
    DictionaryRepository,
    IBookingStatusRepository,
    IPaymentTypeRepository,
    IPositionRepository,
)
from app.modules.dictionaries.service import (
    DictionaryService,
    IBookingStatusService,
    IPaymentTypeService,
    IPositionService,
)


class DictionariesProvider(Provider):
    """DI-провайдер модулей статусов бронирования, способов оплаты и должностей."""

    @provide(scope=Scope.REQUEST, provides=IBookingStatusRepository)
    def get_booking_status_repo(self, session: AsyncSession) -> IBookingStatusRepository:
        return DictionaryRepository(session, BookingStatus)

    @provide(scope=Scope.REQUEST, provides=IPaymentTypeRepository)
    def get_payment_type_repo(self, session: AsyncSession) -> IPaymentTypeRepository:
        return DictionaryRepository(session, PaymentType)

    @provide(scope=Scope.REQUEST, provides=IPositionRepository)
    def get_position_repo(self, session: AsyncSession) -> IPositionRepository:
        return DictionaryRepository(session, Position)

    @provide(scope=Scope.REQUEST, provides=IBookingStatusService)
    def get_booking_status_service(self, repo: IBookingStatusRepository) -> IBookingStatusService:
        return DictionaryService(repo, "status")

    @provide(scope=Scope.REQUEST, provides=IPaymentTypeService)
    def get_payment_type_service(self, repo: IPaymentTypeRepository) -> IPaymentTypeService:
        return DictionaryService(repo, "payment_type")

    @provide(scope=Scope.REQUEST, provides=IPositionService)
    def get_position_service(self, repo: IPositionRepository) -> IPositionService:
        return DictionaryService(repo, "position")
