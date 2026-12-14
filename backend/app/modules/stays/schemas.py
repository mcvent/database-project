from datetime import date as date_type
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class StayCreate(BaseModel):
    """Данные для регистрации проживания (заселения)."""

    client_id: int = Field(gt=0, description="Идентификатор клиента")
    room_id: int = Field(gt=0, description="Идентификатор номера")
    booking_id: int | None = Field(None, gt=0, description="Идентификатор бронирования (если заселение по брони)")
    actual_check_in: date_type = Field(description="Фактическая дата заезда")
    actual_check_out: date_type | None = Field(None, description="Фактическая дата выезда")
    days_count: int | None = Field(None, ge=1, description="Количество оплачиваемых ночей")
    guests_count: int | None = Field(None, ge=1, description="Фактическое количество гостей (не более вместимости номера)")


class StayUpdate(BaseModel):
    """Данные для обновления проживания или оформления выселения."""

    client_id: int | None = Field(None, gt=0, description="Идентификатор клиента")
    room_id: int | None = Field(None, gt=0, description="Идентификатор номера")
    booking_id: int | None = Field(None, gt=0, description="Идентификатор бронирования")
    actual_check_in: date_type | None = Field(None, description="Фактическая дата заезда")
    actual_check_out: date_type | None = Field(None, description="Фактическая дата выезда")
    days_count: int | None = Field(None, ge=1, description="Количество оплачиваемых ночей")
    guests_count: int | None = Field(None, ge=1, description="Фактическое количество гостей")


class StayResponse(BaseModel):
    """Карточка проживания."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="Идентификатор проживания")
    client_id: int = Field(description="Идентификатор клиента")
    room_id: int = Field(description="Идентификатор номера")
    booking_id: int | None = Field(description="Идентификатор бронирования")
    actual_check_in: date_type = Field(description="Фактическая дата заезда")
    actual_check_out: date_type | None = Field(description="Фактическая дата выезда")
    days_count: int | None = Field(description="Количество оплачиваемых ночей")
    guests_count: int | None = Field(description="Количество гостей")


class ProvidedServiceCreate(BaseModel):
    """Данные для регистрации оказанной услуги."""

    stay_id: int = Field(gt=0, description="Идентификатор проживания")
    service_id: int = Field(gt=0, description="Идентификатор услуги")
    quantity: int = Field(gt=0, description="Количество единиц услуги")
    date: date_type | None = Field(None, description="Дата оказания услуги")


class ProvidedServiceUpdate(BaseModel):
    """Данные для обновления оказанной услуги."""

    stay_id: int | None = Field(None, gt=0, description="Идентификатор проживания")
    service_id: int | None = Field(None, gt=0, description="Идентификатор услуги")
    quantity: int | None = Field(None, gt=0, description="Количество единиц услуги")
    date: date_type | None = Field(None, description="Дата оказания услуги")


class ProvidedServiceResponse(BaseModel):
    """Карточка оказанной услуги."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="Идентификатор записи")
    stay_id: int = Field(description="Идентификатор проживания")
    service_id: int = Field(description="Идентификатор услуги")
    quantity: int = Field(description="Количество единиц услуги")
    date: date_type | None = Field(description="Дата оказания услуги")


class PaymentCreate(BaseModel):
    """Данные для регистрации платежа."""

    stay_id: int | None = Field(None, gt=0, description="Идентификатор проживания")
    booking_id: int | None = Field(None, gt=0, description="Идентификатор бронирования")
    payment_type_id: int = Field(gt=0, description="Идентификатор способа оплаты")
    amount: Decimal = Field(description="Сумма платежа (отрицательная для возврата)")
    date: date_type | None = Field(None, description="Дата операции")


class PaymentUpdate(BaseModel):
    """Данные для обновления платежа."""

    stay_id: int | None = Field(None, gt=0, description="Идентификатор проживания")
    booking_id: int | None = Field(None, gt=0, description="Идентификатор бронирования")
    payment_type_id: int | None = Field(None, gt=0, description="Идентификатор способа оплаты")
    amount: Decimal | None = Field(None, description="Сумма платежа")
    date: date_type | None = Field(None, description="Дата операции")


class PaymentResponse(BaseModel):
    """Карточка платежа."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="Идентификатор платежа")
    stay_id: int | None = Field(description="Идентификатор проживания")
    booking_id: int | None = Field(description="Идентификатор бронирования")
    payment_type_id: int = Field(description="Идентификатор способа оплаты")
    amount: Decimal = Field(description="Сумма платежа")
    date: date_type | None = Field(description="Дата операции")


class StayDetailsResponse(BaseModel):
    """Мастер-детальная форма: проживание, оказанные услуги и платежи."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="Идентификатор проживания")
    client_id: int = Field(description="Идентификатор клиента")
    room_id: int = Field(description="Идентификатор номера")
    booking_id: int | None = Field(description="Идентификатор бронирования")
    actual_check_in: date_type = Field(description="Фактическая дата заезда")
    actual_check_out: date_type | None = Field(description="Фактическая дата выезда")
    days_count: int | None = Field(description="Количество оплачиваемых ночей")
    guests_count: int | None = Field(description="Количество гостей")
    provided_services: list[ProvidedServiceResponse] = Field(description="Оказанные в рамках проживания услуги")
    payments: list[PaymentResponse] = Field(description="Платежи по проживанию")
