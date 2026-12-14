from typing import Protocol

from app.core.exceptions import (
    InvalidRatePeriodException,
    ServiceNotFoundException,
    ServiceRateNotFoundException,
)
from app.modules.services.models import Service, ServiceRate
from app.modules.services.repository import IServiceRepository
from app.modules.services.schemas import (
    ActualServicePriceResponse,
    ServiceCreate,
    ServiceRateCreate,
    ServiceRateUpdate,
    ServiceUpdate,
)


class IServiceService(Protocol):
    """Интерфейс сервиса услуг, тарифов и прейскуранта."""

    async def create(self, data: ServiceCreate) -> Service: ...
    async def get_by_id(self, service_id: int) -> Service: ...
    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Service]: ...
    async def get_pricelist(self, skip: int = 0, limit: int = 100) -> list[ActualServicePriceResponse]: ...
    async def update(self, service_id: int, data: ServiceUpdate) -> Service: ...
    async def delete(self, service_id: int) -> None: ...
    async def get_rates(self, skip: int = 0, limit: int = 100) -> list[ServiceRate]: ...
    async def create_rate(self, data: ServiceRateCreate) -> ServiceRate: ...
    async def update_rate(self, rate_id: int, data: ServiceRateUpdate) -> ServiceRate: ...
    async def delete_rate(self, rate_id: int) -> None: ...


class ServiceService:
    """Бизнес-сценарии приложения для работы с услугами и их тарифами."""

    def __init__(self, repo: IServiceRepository):
        self._repo = repo

    async def create(self, data: ServiceCreate) -> Service:
        service = Service(name=data.name, unit=data.unit)
        return await self._repo.create(service)

    async def get_by_id(self, service_id: int) -> Service:
        service = await self._repo.get_by_id(service_id)
        if not service:
            raise ServiceNotFoundException(service_id)
        return service

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Service]:
        return await self._repo.get_all(skip, limit)

    async def get_pricelist(self, skip: int = 0, limit: int = 100) -> list[ActualServicePriceResponse]:
        return await self._repo.get_pricelist(skip, limit)

    async def update(self, service_id: int, data: ServiceUpdate) -> Service:
        service = await self.get_by_id(service_id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(service, field, value)
        return await self._repo.update(service)

    async def delete(self, service_id: int) -> None:
        await self.get_by_id(service_id)
        await self._repo.delete(service_id)

    async def get_rates(self, skip: int = 0, limit: int = 100) -> list[ServiceRate]:
        return await self._repo.get_rates(skip, limit)

    async def create_rate(self, data: ServiceRateCreate) -> ServiceRate:
        rate = ServiceRate(
            service_id=data.service_id,
            start_date=data.start_date,
            end_date=data.end_date,
            price=data.price,
        )
        return await self._repo.create_rate(rate)

    async def update_rate(self, rate_id: int, data: ServiceRateUpdate) -> ServiceRate:
        rate = await self._repo.get_rate_by_id(rate_id)
        if not rate:
            raise ServiceRateNotFoundException(rate_id)
        values = data.model_dump(exclude_unset=True)
        start_date = values.get("start_date", rate.start_date)
        end_date = values.get("end_date", rate.end_date)
        if start_date >= end_date:
            raise InvalidRatePeriodException()
        for field, value in values.items():
            setattr(rate, field, value)
        return await self._repo.update_rate(rate)

    async def delete_rate(self, rate_id: int) -> None:
        rate = await self._repo.get_rate_by_id(rate_id)
        if not rate:
            raise ServiceRateNotFoundException(rate_id)
        await self._repo.delete_rate(rate_id)
