from datetime import date as date_type
from decimal import Decimal

from pydantic import BaseModel, Field


class BookingSearchItem(BaseModel):
    """Агрегированная карточка поиска: клиент, бронь, отель, статус, проживание и сумма платежей."""

    booking_id: int = Field(description="Идентификатор бронирования")
    client_id: int = Field(description="Идентификатор клиента")
    client_name: str = Field(description="ФИО клиента")
    client_phone: str | None = Field(description="Телефон клиента")
    hotel_id: int = Field(description="Идентификатор гостиницы")
    hotel_name: str = Field(description="Название гостиницы")
    room_type_id: int = Field(description="Идентификатор типа номера")
    room_type_name: str = Field(description="Название типа номера")
    status_id: int = Field(description="Идентификатор статуса бронирования")
    status_name: str = Field(description="Название статуса бронирования")
    stay_id: int | None = Field(description="Идентификатор проживания по брони")
    room_id: int | None = Field(description="Идентификатор заселённого номера")
    room_number: str | None = Field(description="Номер комнаты")
    check_in_date: date_type | None = Field(description="Плановая дата заезда по брони")
    check_out_date: date_type | None = Field(description="Плановая дата выезда по брони")
    actual_check_in: date_type | None = Field(description="Фактическая дата заезда")
    actual_check_out: date_type | None = Field(description="Фактическая дата выезда")
    total_paid: Decimal = Field(description="Суммарная сумма платежей и предоплат по брони и проживанию")


class ReviewSearchItem(BaseModel):
    """Отзыв гостя, найденный полнотекстовым поиском."""

    id: int = Field(description="Идентификатор отзыва")
    stay_id: int = Field(description="Идентификатор проживания")
    client_id: int = Field(description="Идентификатор клиента")
    client_name: str = Field(description="ФИО автора отзыва")
    rating: int | None = Field(description="Оценка проживания от 1 до 5")
    text: str | None = Field(description="Текст отзыва")
    date: date_type | None = Field(description="Дата отзыва")
