from typing import Protocol

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.modules.services.models import Service, ServiceRate, actual_services_prices_view
from app.modules.services.schemas import ActualServicePriceResponse


class IServiceRepository(Protocol):
    """Интерфейс репозитория услуг, тарифов и прейскуранта."""

    async def get_by_id(self, service_id: int) -> Service | None: ...
    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Service]: ...
    async def get_pricelist(self, skip: int = 0, limit: int = 100) -> list[ActualServicePriceResponse]: ...
    async def create(self, service: Service) -> Service: ...
    async def update(self, service: Service) -> Service: ...
    async def delete(self, service_id: int) -> None: ...
    async def get_rates(self, skip: int = 0, limit: int = 100) -> list[ServiceRate]: ...
    async def get_rate_by_id(self, rate_id: int) -> ServiceRate | None: ...
    async def create_rate(self, rate: ServiceRate) -> ServiceRate: ...
    async def update_rate(self, rate: ServiceRate) -> ServiceRate: ...
    async def delete_rate(self, rate_id: int) -> None: ...


class ServiceRepository:
    """Реализация репозитория услуг на SQLAlchemy."""

    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, service_id: int) -> Service | None:
        result = await self._session.execute(select(Service).where(Service.id == service_id))
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Service]:
        result = await self._session.execute(
            select(Service).order_by(Service.id).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    async def get_pricelist(self, skip: int = 0, limit: int = 100) -> list[ActualServicePriceResponse]:
        """Возвращает актуальный прейскурант услуг из представления view_actual_services_prices."""
        result = await self._session.execute(
            select(actual_services_prices_view)
            .order_by(actual_services_prices_view.c.service_name)
            .offset(skip)
            .limit(limit)
        )
        return [ActualServicePriceResponse(**dict(row._mapping)) for row in result.all()]

    async def create(self, service: Service) -> Service:
        self._session.add(service)
        await self._session.commit()
        await self._session.refresh(service)
        return service

    async def update(self, service: Service) -> Service:
        await self._session.commit()
        await self._session.refresh(service)
        return service

    async def delete(self, service_id: int) -> None:
        await self._session.execute(delete(Service).where(Service.id == service_id))
        await self._session.commit()

    async def get_rates(self, skip: int = 0, limit: int = 100) -> list[ServiceRate]:
        result = await self._session.execute(
            select(ServiceRate)
            .options(selectinload(ServiceRate.service))
            .order_by(ServiceRate.id)
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_rate_by_id(self, rate_id: int) -> ServiceRate | None:
        result = await self._session.execute(select(ServiceRate).where(ServiceRate.id == rate_id))
        return result.scalar_one_or_none()

    async def create_rate(self, rate: ServiceRate) -> ServiceRate:
        self._session.add(rate)
        await self._session.commit()
        await self._session.refresh(rate)
        return rate

    async def update_rate(self, rate: ServiceRate) -> ServiceRate:
        await self._session.commit()
        await self._session.refresh(rate)
        return rate

    async def delete_rate(self, rate_id: int) -> None:
        await self._session.execute(delete(ServiceRate).where(ServiceRate.id == rate_id))
        await self._session.commit()
