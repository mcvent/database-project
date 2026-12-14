from datetime import date
from decimal import Decimal
from typing import Protocol

from app.core.exceptions import (
    BadRequestException,
    ClientNotFoundException,
    HotelNotFoundException,
    StayNotFoundException,
)
from app.modules.reports.repository import IReportRepository
from app.modules.reports.schemas import (
    AvailableRoomItem,
    CurrentGuestItem,
    HotelLoadItem,
    StayInvoiceItem,
)


class IReportService(Protocol):
    """Интерфейс сервиса экранных отчётов."""

    async def get_stay_total_cost(self, stay_id: int) -> Decimal: ...
    async def get_stay_invoice(self, stay_id: int) -> list[StayInvoiceItem]: ...
    async def get_client_category(self, client_id: int, vip_threshold: int, gold_threshold: int) -> str: ...
    async def get_available_rooms(self, hotel_id: int, check_in: date, check_out: date) -> list[AvailableRoomItem]: ...
    async def accrue_bonus_points(self, percent: Decimal) -> int: ...
    async def get_current_guests(self, skip: int = 0, limit: int = 100) -> list[CurrentGuestItem]: ...
    async def get_hotel_load(self, skip: int = 0, limit: int = 100) -> list[HotelLoadItem]: ...
    async def refresh_hotel_load(self) -> None: ...


class ReportService:
    """Сценарии генерации отчётов на основе хранимых функций и представлений PostgreSQL."""

    def __init__(self, repo: IReportRepository):
        self._repo = repo

    async def get_stay_total_cost(self, stay_id: int) -> Decimal:
        if not await self._repo.stay_exists(stay_id):
            raise StayNotFoundException(stay_id)
        return await self._repo.get_stay_total_cost(stay_id)

    async def get_stay_invoice(self, stay_id: int) -> list[StayInvoiceItem]:
        if not await self._repo.stay_exists(stay_id):
            raise StayNotFoundException(stay_id)
        return await self._repo.get_stay_invoice(stay_id)

    async def get_client_category(self, client_id: int, vip_threshold: int, gold_threshold: int) -> str:
        if not await self._repo.client_exists(client_id):
            raise ClientNotFoundException(client_id)
        if vip_threshold <= gold_threshold:
            raise BadRequestException("Порог VIP-категории должен быть больше порога Gold-категории")
        return await self._repo.get_client_category(client_id, vip_threshold, gold_threshold)

    async def get_available_rooms(self, hotel_id: int, check_in: date, check_out: date) -> list[AvailableRoomItem]:
        if not await self._repo.hotel_exists(hotel_id):
            raise HotelNotFoundException(hotel_id)
        if check_in >= check_out:
            raise BadRequestException("Дата заезда должна быть раньше даты выезда")
        return await self._repo.get_available_rooms(hotel_id, check_in, check_out)

    async def accrue_bonus_points(self, percent: Decimal) -> int:
        return await self._repo.accrue_bonus_points(percent)

    async def get_current_guests(self, skip: int = 0, limit: int = 100) -> list[CurrentGuestItem]:
        return await self._repo.get_current_guests(skip, limit)

    async def get_hotel_load(self, skip: int = 0, limit: int = 100) -> list[HotelLoadItem]:
        return await self._repo.get_hotel_load(skip, limit)

    async def refresh_hotel_load(self) -> None:
        await self._repo.refresh_hotel_load()
