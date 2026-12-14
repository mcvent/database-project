from typing import Generic, Protocol, TypeVar

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.dictionaries.models import BookingStatus, PaymentType, Position

T = TypeVar("T", BookingStatus, PaymentType, Position)


class IBookingStatusRepository(Protocol):
    """Интерфейс репозитория статусов бронирования."""

    async def get_by_id(self, record_id: int) -> BookingStatus | None: ...
    async def get_all(self, skip: int = 0, limit: int = 100) -> list[BookingStatus]: ...
    async def create(self, record: BookingStatus) -> BookingStatus: ...
    async def update(self, record: BookingStatus) -> BookingStatus: ...
    async def delete(self, record_id: int) -> None: ...


class IPaymentTypeRepository(Protocol):
    """Интерфейс репозитория способов оплаты."""

    async def get_by_id(self, record_id: int) -> PaymentType | None: ...
    async def get_all(self, skip: int = 0, limit: int = 100) -> list[PaymentType]: ...
    async def create(self, record: PaymentType) -> PaymentType: ...
    async def update(self, record: PaymentType) -> PaymentType: ...
    async def delete(self, record_id: int) -> None: ...


class IPositionRepository(Protocol):
    """Интерфейс репозитория должностей."""

    async def get_by_id(self, record_id: int) -> Position | None: ...
    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Position]: ...
    async def create(self, record: Position) -> Position: ...
    async def update(self, record: Position) -> Position: ...
    async def delete(self, record_id: int) -> None: ...


class DictionaryRepository(Generic[T]):
    """Обобщённый репозиторий для справочников статусов, способов оплаты и должностей."""

    def __init__(self, session: AsyncSession, model: type[T]):
        self._session = session
        self._model = model

    async def get_by_id(self, record_id: int) -> T | None:
        result = await self._session.execute(select(self._model).where(self._model.id == record_id))
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[T]:
        result = await self._session.execute(
            select(self._model).order_by(self._model.id).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    async def create(self, record: T) -> T:
        self._session.add(record)
        await self._session.commit()
        await self._session.refresh(record)
        return record

    async def update(self, record: T) -> T:
        await self._session.commit()
        await self._session.refresh(record)
        return record

    async def delete(self, record_id: int) -> None:
        await self._session.execute(delete(self._model).where(self._model.id == record_id))
        await self._session.commit()
