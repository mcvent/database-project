from datetime import date
from decimal import Decimal
from typing import Protocol

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.clients.models import Client
from app.modules.hotels.models import Hotel
from app.modules.reports.models import current_guests_view, hotel_load_mat_view
from app.modules.reports.schemas import (
    AvailableRoomItem,
    CurrentGuestItem,
    HotelLoadItem,
    StayInvoiceItem,
)
from app.modules.stays.models import Stay


class IReportRepository(Protocol):
    """Интерфейс репозитория экранных отчётов и хранимых функций PostgreSQL."""

    async def stay_exists(self, stay_id: int) -> bool: ...
    async def client_exists(self, client_id: int) -> bool: ...
    async def hotel_exists(self, hotel_id: int) -> bool: ...
    async def get_stay_total_cost(self, stay_id: int) -> Decimal: ...
    async def get_stay_invoice(self, stay_id: int) -> list[StayInvoiceItem]: ...
    async def get_client_category(self, client_id: int, vip_threshold: int, gold_threshold: int) -> str: ...
    async def get_available_rooms(self, hotel_id: int, check_in: date, check_out: date) -> list[AvailableRoomItem]: ...
    async def accrue_bonus_points(self, percent: Decimal) -> int: ...
    async def get_current_guests(self, skip: int = 0, limit: int = 100) -> list[CurrentGuestItem]: ...
    async def get_hotel_load(self, skip: int = 0, limit: int = 100) -> list[HotelLoadItem]: ...
    async def refresh_hotel_load(self) -> None: ...


class ReportRepository:
    """Реализация репозитория отчётов: вызовы хранимых функций через SQL и чтение представлений."""

    def __init__(self, session: AsyncSession):
        self._session = session

    async def stay_exists(self, stay_id: int) -> bool:
        result = await self._session.execute(select(Stay.id).where(Stay.id == stay_id))
        return result.scalar_one_or_none() is not None

    async def client_exists(self, client_id: int) -> bool:
        result = await self._session.execute(select(Client.id).where(Client.id == client_id))
        return result.scalar_one_or_none() is not None

    async def hotel_exists(self, hotel_id: int) -> bool:
        result = await self._session.execute(select(Hotel.id).where(Hotel.id == hotel_id))
        return result.scalar_one_or_none() is not None

    async def get_stay_total_cost(self, stay_id: int) -> Decimal:
        result = await self._session.execute(
            text("SELECT get_stay_total_cost(:stay_id) AS total_cost"),
            {"stay_id": stay_id},
        )
        return result.scalar_one()

    async def get_stay_invoice(self, stay_id: int) -> list[StayInvoiceItem]:
        result = await self._session.execute(
            text("SELECT * FROM get_stay_invoice(:stay_id)"),
            {"stay_id": stay_id},
        )
        return [StayInvoiceItem(**dict(row._mapping)) for row in result.all()]

    async def get_client_category(self, client_id: int, vip_threshold: int, gold_threshold: int) -> str:
        result = await self._session.execute(
            text(
                "SELECT get_client_category(:client_id, :vip_threshold, :gold_threshold) AS category"
            ),
            {
                "client_id": client_id,
                "vip_threshold": vip_threshold,
                "gold_threshold": gold_threshold,
            },
        )
        return result.scalar_one()

    async def get_available_rooms(self, hotel_id: int, check_in: date, check_out: date) -> list[AvailableRoomItem]:
        result = await self._session.execute(
            text("SELECT * FROM get_available_rooms(:hotel_id, :check_in, :check_out)"),
            {"hotel_id": hotel_id, "check_in": check_in, "check_out": check_out},
        )
        return [AvailableRoomItem(**dict(row._mapping)) for row in result.all()]

    async def accrue_bonus_points(self, percent: Decimal) -> int:
        """Вызывает функцию начисления бонусов и фиксирует транзакцию в PostgreSQL."""
        result = await self._session.execute(
            text("SELECT accrue_bonus_points(:percent) AS total_accrued_points"),
            {"percent": percent},
        )
        total_points = result.scalar_one()
        await self._session.commit()
        return total_points

    async def get_current_guests(self, skip: int = 0, limit: int = 100) -> list[CurrentGuestItem]:
        """Возвращает список проживающих на текущий момент из представления view_current_guests."""
        result = await self._session.execute(
            select(current_guests_view)
            .order_by(current_guests_view.c.hotel_name, current_guests_view.c.room_number)
            .offset(skip)
            .limit(limit)
        )
        return [CurrentGuestItem(**dict(row._mapping)) for row in result.all()]

    async def get_hotel_load(self, skip: int = 0, limit: int = 100) -> list[HotelLoadItem]:
        """Возвращает статистику загрузки отелей из материализованного представления."""
        result = await self._session.execute(
            select(hotel_load_mat_view)
            .order_by(hotel_load_mat_view.c.hotel_name, hotel_load_mat_view.c.room_type_name)
            .offset(skip)
            .limit(limit)
        )
        return [HotelLoadItem(**dict(row._mapping)) for row in result.all()]

    async def refresh_hotel_load(self) -> None:
        """Пересчитывает материализованное представление mat_view_hotel_load."""
        await self._session.execute(text("REFRESH MATERIALIZED VIEW mat_view_hotel_load"))
        await self._session.commit()
