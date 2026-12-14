from dishka import Provider, Scope, provide
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.stays.repository import (
    IPaymentRepository,
    IProvidedServiceRepository,
    IStayRepository,
    PaymentRepository,
    ProvidedServiceRepository,
    StayRepository,
)
from app.modules.stays.service import (
    IPaymentService,
    IProvidedServiceService,
    IStayService,
    PaymentService,
    ProvidedServiceService,
    StayService,
)


class StaysProvider(Provider):
    """DI-провайдер модуля проживаний, оказанных услуг и платежей."""

    @provide(scope=Scope.REQUEST, provides=IStayRepository)
    async def get_stay_repo(self, session: AsyncSession) -> IStayRepository:
        return StayRepository(session)

    @provide(scope=Scope.REQUEST, provides=IStayService)
    async def get_stay_service(self, repo: IStayRepository) -> IStayService:
        return StayService(repo)

    @provide(scope=Scope.REQUEST, provides=IProvidedServiceRepository)
    async def get_provided_service_repo(self, session: AsyncSession) -> IProvidedServiceRepository:
        return ProvidedServiceRepository(session)

    @provide(scope=Scope.REQUEST, provides=IProvidedServiceService)
    async def get_provided_service_service(self, repo: IProvidedServiceRepository) -> IProvidedServiceService:
        return ProvidedServiceService(repo)

    @provide(scope=Scope.REQUEST, provides=IPaymentRepository)
    async def get_payment_repo(self, session: AsyncSession) -> IPaymentRepository:
        return PaymentRepository(session)

    @provide(scope=Scope.REQUEST, provides=IPaymentService)
    async def get_payment_service(self, repo: IPaymentRepository) -> IPaymentService:
        return PaymentService(repo)
