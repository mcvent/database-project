from typing import Protocol

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.modules.stays.models import Payment, ProvidedService, Stay


class IStayRepository(Protocol):
    """Интерфейс репозитория проживаний."""

    async def get_by_id(self, stay_id: int) -> Stay | None: ...
    async def get_details(self, stay_id: int) -> Stay | None: ...
    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Stay]: ...
    async def create(self, stay: Stay) -> Stay: ...
    async def update(self, stay: Stay) -> Stay: ...
    async def delete(self, stay_id: int) -> None: ...


class IProvidedServiceRepository(Protocol):
    """Интерфейс репозитория оказанных услуг."""

    async def get_by_id(self, provided_service_id: int) -> ProvidedService | None: ...
    async def get_all(self, stay_id: int | None = None, skip: int = 0, limit: int = 100) -> list[ProvidedService]: ...
    async def create(self, record: ProvidedService) -> ProvidedService: ...
    async def update(self, record: ProvidedService) -> ProvidedService: ...
    async def delete(self, provided_service_id: int) -> None: ...


class IPaymentRepository(Protocol):
    """Интерфейс репозитория платежей."""

    async def get_by_id(self, payment_id: int) -> Payment | None: ...
    async def get_all(self, stay_id: int | None = None, booking_id: int | None = None, skip: int = 0, limit: int = 100) -> list[Payment]: ...
    async def create(self, payment: Payment) -> Payment: ...
    async def update(self, payment: Payment) -> Payment: ...
    async def delete(self, payment_id: int) -> None: ...


class StayRepository:
    """Реализация репозитория проживаний на SQLAlchemy."""

    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, stay_id: int) -> Stay | None:
        result = await self._session.execute(select(Stay).where(Stay.id == stay_id))
        return result.scalar_one_or_none()

    async def get_details(self, stay_id: int) -> Stay | None:
        """Загружает проживание вместе с оказанными услугами и платежами без N+1."""
        result = await self._session.execute(
            select(Stay)
            .where(Stay.id == stay_id)
            .options(
                selectinload(Stay.provided_services),
                selectinload(Stay.payments),
            )
        )
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Stay]:
        result = await self._session.execute(
            select(Stay).order_by(Stay.id).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    async def create(self, stay: Stay) -> Stay:
        self._session.add(stay)
        await self._session.commit()
        await self._session.refresh(stay)
        return stay

    async def update(self, stay: Stay) -> Stay:
        await self._session.commit()
        await self._session.refresh(stay)
        return stay

    async def delete(self, stay_id: int) -> None:
        """Удаляет проживание средствами БД, чтобы сработал триггер очистки услуг и журналирования."""
        await self._session.execute(delete(Stay).where(Stay.id == stay_id))
        await self._session.commit()


class ProvidedServiceRepository:
    """Реализация репозитория оказанных услуг на SQLAlchemy."""

    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, provided_service_id: int) -> ProvidedService | None:
        result = await self._session.execute(
            select(ProvidedService).where(ProvidedService.id == provided_service_id)
        )
        return result.scalar_one_or_none()

    async def get_all(self, stay_id: int | None = None, skip: int = 0, limit: int = 100) -> list[ProvidedService]:
        query = select(ProvidedService)
        if stay_id is not None:
            query = query.where(ProvidedService.stay_id == stay_id)
        result = await self._session.execute(
            query.order_by(ProvidedService.id).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    async def create(self, record: ProvidedService) -> ProvidedService:
        self._session.add(record)
        await self._session.commit()
        await self._session.refresh(record)
        return record

    async def update(self, record: ProvidedService) -> ProvidedService:
        await self._session.commit()
        await self._session.refresh(record)
        return record

    async def delete(self, provided_service_id: int) -> None:
        await self._session.execute(
            delete(ProvidedService).where(ProvidedService.id == provided_service_id)
        )
        await self._session.commit()


class PaymentRepository:
    """Реализация репозитория платежей на SQLAlchemy."""

    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, payment_id: int) -> Payment | None:
        result = await self._session.execute(select(Payment).where(Payment.id == payment_id))
        return result.scalar_one_or_none()

    async def get_all(
        self,
        stay_id: int | None = None,
        booking_id: int | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Payment]:
        query = select(Payment)
        if stay_id is not None:
            query = query.where(Payment.stay_id == stay_id)
        if booking_id is not None:
            query = query.where(Payment.booking_id == booking_id)
        result = await self._session.execute(
            query.order_by(Payment.id).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    async def create(self, payment: Payment) -> Payment:
        self._session.add(payment)
        await self._session.commit()
        await self._session.refresh(payment)
        return payment

    async def update(self, payment: Payment) -> Payment:
        await self._session.commit()
        await self._session.refresh(payment)
        return payment

    async def delete(self, payment_id: int) -> None:
        await self._session.execute(delete(Payment).where(Payment.id == payment_id))
        await self._session.commit()
