from typing import Protocol

from app.core.exceptions import (
    PaymentNotFoundException,
    ProvidedServiceNotFoundException,
    StayNotFoundException,
)
from app.modules.stays.models import Payment, ProvidedService, Stay
from app.modules.stays.repository import IPaymentRepository, IProvidedServiceRepository, IStayRepository
from app.modules.stays.schemas import (
    PaymentCreate,
    PaymentUpdate,
    ProvidedServiceCreate,
    ProvidedServiceUpdate,
    StayCreate,
    StayUpdate,
)


class IStayService(Protocol):
    """Интерфейс сервиса проживаний."""

    async def create(self, data: StayCreate) -> Stay: ...
    async def get_by_id(self, stay_id: int) -> Stay: ...
    async def get_details(self, stay_id: int) -> Stay: ...
    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Stay]: ...
    async def update(self, stay_id: int, data: StayUpdate) -> Stay: ...
    async def delete(self, stay_id: int) -> None: ...


class IProvidedServiceService(Protocol):
    """Интерфейс сервиса оказанных услуг."""

    async def create(self, data: ProvidedServiceCreate) -> ProvidedService: ...
    async def get_by_id(self, provided_service_id: int) -> ProvidedService: ...
    async def get_all(self, stay_id: int | None = None, skip: int = 0, limit: int = 100) -> list[ProvidedService]: ...
    async def update(self, provided_service_id: int, data: ProvidedServiceUpdate) -> ProvidedService: ...
    async def delete(self, provided_service_id: int) -> None: ...


class IPaymentService(Protocol):
    """Интерфейс сервиса платежей."""

    async def create(self, data: PaymentCreate) -> Payment: ...
    async def get_by_id(self, payment_id: int) -> Payment: ...
    async def get_all(self, stay_id: int | None = None, booking_id: int | None = None, skip: int = 0, limit: int = 100) -> list[Payment]: ...
    async def update(self, payment_id: int, data: PaymentUpdate) -> Payment: ...
    async def delete(self, payment_id: int) -> None: ...


class StayService:
    """Бизнес-сценарии приложения для заселения, выселения и просмотра проживаний."""

    def __init__(self, repo: IStayRepository):
        self._repo = repo

    async def create(self, data: StayCreate) -> Stay:
        stay = Stay(
            client_id=data.client_id,
            room_id=data.room_id,
            booking_id=data.booking_id,
            actual_check_in=data.actual_check_in,
            actual_check_out=data.actual_check_out,
            days_count=data.days_count,
            guests_count=data.guests_count,
        )
        return await self._repo.create(stay)

    async def get_by_id(self, stay_id: int) -> Stay:
        stay = await self._repo.get_by_id(stay_id)
        if not stay:
            raise StayNotFoundException(stay_id)
        return stay

    async def get_details(self, stay_id: int) -> Stay:
        stay = await self._repo.get_details(stay_id)
        if not stay:
            raise StayNotFoundException(stay_id)
        return stay

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Stay]:
        return await self._repo.get_all(skip, limit)

    async def update(self, stay_id: int, data: StayUpdate) -> Stay:
        stay = await self.get_by_id(stay_id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(stay, field, value)
        return await self._repo.update(stay)

    async def delete(self, stay_id: int) -> None:
        await self.get_by_id(stay_id)
        await self._repo.delete(stay_id)


class ProvidedServiceService:
    """Бизнес-сценарии приложения для учёта оказанных услуг."""

    def __init__(self, repo: IProvidedServiceRepository):
        self._repo = repo

    async def create(self, data: ProvidedServiceCreate) -> ProvidedService:
        record = ProvidedService(
            stay_id=data.stay_id,
            service_id=data.service_id,
            quantity=data.quantity,
            date=data.date,
        )
        return await self._repo.create(record)

    async def get_by_id(self, provided_service_id: int) -> ProvidedService:
        record = await self._repo.get_by_id(provided_service_id)
        if not record:
            raise ProvidedServiceNotFoundException(provided_service_id)
        return record

    async def get_all(self, stay_id: int | None = None, skip: int = 0, limit: int = 100) -> list[ProvidedService]:
        return await self._repo.get_all(stay_id, skip, limit)

    async def update(self, provided_service_id: int, data: ProvidedServiceUpdate) -> ProvidedService:
        record = await self.get_by_id(provided_service_id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(record, field, value)
        return await self._repo.update(record)

    async def delete(self, provided_service_id: int) -> None:
        await self.get_by_id(provided_service_id)
        await self._repo.delete(provided_service_id)


class PaymentService:
    """Бизнес-сценарии приложения для учёта платежей."""

    def __init__(self, repo: IPaymentRepository):
        self._repo = repo

    async def create(self, data: PaymentCreate) -> Payment:
        payment = Payment(
            stay_id=data.stay_id,
            booking_id=data.booking_id,
            payment_type_id=data.payment_type_id,
            amount=data.amount,
            date=data.date,
        )
        return await self._repo.create(payment)

    async def get_by_id(self, payment_id: int) -> Payment:
        payment = await self._repo.get_by_id(payment_id)
        if not payment:
            raise PaymentNotFoundException(payment_id)
        return payment

    async def get_all(
        self,
        stay_id: int | None = None,
        booking_id: int | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Payment]:
        return await self._repo.get_all(stay_id, booking_id, skip, limit)

    async def update(self, payment_id: int, data: PaymentUpdate) -> Payment:
        payment = await self.get_by_id(payment_id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(payment, field, value)
        return await self._repo.update(payment)

    async def delete(self, payment_id: int) -> None:
        await self.get_by_id(payment_id)
        await self._repo.delete(payment_id)
