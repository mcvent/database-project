from typing import Protocol

from pydantic import BaseModel

from app.core.exceptions import (
    BookingStatusNotFoundException,
    PaymentTypeNotFoundException,
    PositionNotFoundException,
)
from app.modules.dictionaries.models import BookingStatus, PaymentType, Position
from app.modules.dictionaries.repository import (
    IBookingStatusRepository,
    IPaymentTypeRepository,
    IPositionRepository,
)
from app.modules.dictionaries.schemas import PaymentTypeCreate


class IBookingStatusService(Protocol):
    """Интерфейс сервиса статусов бронирования."""

    async def create(self, data: BaseModel) -> BookingStatus: ...
    async def get_by_id(self, record_id: int) -> BookingStatus: ...
    async def get_all(self, skip: int = 0, limit: int = 100) -> list[BookingStatus]: ...
    async def update(self, record_id: int, data: BaseModel) -> BookingStatus: ...
    async def delete(self, record_id: int) -> None: ...


class IPaymentTypeService(Protocol):
    """Интерфейс сервиса способов оплаты."""

    async def create(self, data: PaymentTypeCreate) -> PaymentType: ...
    async def get_by_id(self, record_id: int) -> PaymentType: ...
    async def get_all(self, skip: int = 0, limit: int = 100) -> list[PaymentType]: ...
    async def update(self, record_id: int, data: BaseModel) -> PaymentType: ...
    async def delete(self, record_id: int) -> None: ...


class IPositionService(Protocol):
    """Интерфейс сервиса должностей."""

    async def create(self, data: BaseModel) -> Position: ...
    async def get_by_id(self, record_id: int) -> Position: ...
    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Position]: ...
    async def update(self, record_id: int, data: BaseModel) -> Position: ...
    async def delete(self, record_id: int) -> None: ...


class DictionaryService:
    """Сервис управления справочниками статусов бронирования, способов оплаты и должностей."""

    def __init__(self, repo: IBookingStatusRepository | IPaymentTypeRepository | IPositionRepository, kind: str):
        self._repo = repo
        self._kind = kind

    async def create(self, data: BaseModel) -> object:
        record = self._build_model(data)
        return await self._repo.create(record)

    async def get_by_id(self, record_id: int) -> object:
        record = await self._repo.get_by_id(record_id)
        if not record:
            self._raise_not_found(record_id)
        return record

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[object]:
        return await self._repo.get_all(skip, limit)

    async def update(self, record_id: int, data: BaseModel) -> object:
        record = await self.get_by_id(record_id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(record, field, value)
        return await self._repo.update(record)

    async def delete(self, record_id: int) -> None:
        await self.get_by_id(record_id)
        await self._repo.delete(record_id)

    def _build_model(self, data: BaseModel) -> object:
        if self._kind == "payment_type" and isinstance(data, PaymentTypeCreate):
            return PaymentType(name=data.name, commision=data.commision)
        return {"status": BookingStatus, "position": Position}[self._kind](name=data.name)

    def _raise_not_found(self, record_id: int) -> None:
        if self._kind == "status":
            raise BookingStatusNotFoundException(record_id)
        if self._kind == "payment_type":
            raise PaymentTypeNotFoundException(record_id)
        raise PositionNotFoundException(record_id)
