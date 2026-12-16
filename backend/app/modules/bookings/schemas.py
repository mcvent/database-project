from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class BookingResponse(BaseModel):
    """Карточка бронирования."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="Идентификатор бронирования")
    client_id: int = Field(description="Идентификатор клиента")
    room_type_id: int = Field(description="Идентификатор типа номера")
    status_id: int = Field(description="Идентификатор статуса бронирования")
    employee_id: int | None = Field(description="Идентификатор сотрудника, оформившего бронь")
    booking_date: date | None = Field(description="Дата оформления бронирования")
    check_in_date: date | None = Field(description="Плановая дата заезда")
    check_out_date: date | None = Field(description="Плановая дата выезда")
    guests_count: int | None = Field(description="Количество гостей")
    prepayment: Decimal | None = Field(description="Сумма предоплаты")


class NewBookingViewCreate(BaseModel):
    """Форма создания бронирования через представление view_new_booking по паспорту клиента."""

    client_passport: str = Field(min_length=3, max_length=50, description="Серия и номер паспорта клиента")
    room_type_id: int = Field(gt=0, description="Идентификатор желаемого типа номера")
    status_id: int = Field(1, gt=0, description="Идентификатор статуса бронирования (по умолчанию 1 — «Ожидание приезда»)")
    employee_id: int | None = Field(None, gt=0, description="Идентификатор сотрудника, оформившего бронь")
    check_in_date: date = Field(description="Плановая дата заезда")
    check_out_date: date = Field(description="Плановая дата выезда")
    guests_count: int = Field(gt=0, description="Количество гостей")
    prepayment: Decimal = Field(Decimal("0.00"), ge=0, description="Сумма предоплаты (при значении больше нуля триггер создаёт платёж)")


class ActiveBookingViewUpdate(BaseModel):
    """Форма изменения активной брони через представление view_active_bookings."""

    status_id: int | None = Field(None, gt=0, description="Новый идентификатор статуса бронирования")
    guests_count: int | None = Field(None, gt=0, description="Новое количество гостей")
    client_id: int | None = Field(None, gt=0, description="Попытка указать другого клиента будет отклонена триггером базы данных")


class TwoGuestsBookingViewCreate(BaseModel):
    """Форма создания брони на двух гостей через представление view_local_2_guests с WITH CASCADED CHECK OPTION."""

    client_id: int = Field(gt=0, description="Идентификатор клиента")
    room_type_id: int = Field(gt=0, description="Идентификатор типа номера")
    status_id: int = Field(1, gt=0, description="Идентификатор статуса (CASCADED CHECK OPTION разрешает только 1 — «Ожидание приезда»)")
    employee_id: int | None = Field(None, gt=0, description="Идентификатор сотрудника")
    check_in_date: date = Field(description="Плановая дата заезда")
    check_out_date: date = Field(description="Плановая дата выезда")
    guests_count: int = Field(2, gt=0, description="Количество гостей (CASCADED CHECK OPTION разрешает только 2)")
    prepayment: Decimal = Field(Decimal("0.00"), ge=0, description="Сумма предоплаты")
