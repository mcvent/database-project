from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field


class StayCostResponse(BaseModel):
    """Итоговая стоимость проживания с учётом оказанных услуг."""

    stay_id: int = Field(description="Идентификатор проживания")
    total_cost: Decimal = Field(description="Полная стоимость проживания и услуг в рублях")


class StayInvoiceItem(BaseModel):
    """Строка детализации счёта за оказанные услуги."""

    service_name: str = Field(description="Название услуги")
    quantity: int = Field(description="Количество единиц услуги")
    price: Decimal = Field(description="Цена за единицу по актуальному тарифу")
    total: Decimal = Field(description="Стоимость позиции")


class ClientCategoryResponse(BaseModel):
    """Категория лояльности клиента по числу завершённых проживаний."""

    client_id: int = Field(description="Идентификатор клиента")
    category: str = Field(description="Категория лояльности: VIP, Gold или Standard")


class AvailableRoomItem(BaseModel):
    """Свободный номер отеля на выбранные даты."""

    room_id: int = Field(description="Идентификатор номера")
    room_number: str = Field(description="Номер комнаты")
    room_type_name: str = Field(description="Название типа номера")
    capacity: int = Field(description="Вместимость номера (число гостей)")
    price_per_night: Decimal = Field(description="Цена за ночь по актуальному тарифу")


class AccrueBonusesRequest(BaseModel):
    """Параметры массового начисления бонусных баллов."""

    percent: Decimal = Field(
        gt=0,
        le=100,
        description="Процент начисления бонусных баллов от стоимости завершённых проживаний",
    )


class AccrueBonusesResponse(BaseModel):
    """Результат начисления бонусных баллов."""

    percent: Decimal = Field(description="Применённый процент начисления")
    total_accrued_points: int = Field(description="Общее количество начисленных бонусных баллов")


class CurrentGuestItem(BaseModel):
    """Запись о проживающем сейчас госте из представления view_current_guests."""

    hotel_name: str = Field(description="Название гостиницы")
    room_number: str = Field(description="Номер комнаты")
    client_name: str = Field(description="ФИО гостя")
    client_phone: str | None = Field(description="Телефон гостя")
    actual_check_in: date = Field(description="Фактическая дата заезда")
    actual_check_out: date | None = Field(description="Фактическая или плановая дата выезда")


class HotelLoadItem(BaseModel):
    """Строка статистики загрузки отеля из материализованного представления mat_view_hotel_load."""

    hotel_name: str = Field(description="Название гостиницы")
    room_type_name: str = Field(description="Название типа номера")
    total_stays: int = Field(description="Общее количество проживаний")
    avg_days: Decimal | None = Field(description="Средняя продолжительность проживания в сутках")
    total_days: int | None = Field(description="Суммарное количество суток проживания")


class ReportMessageResponse(BaseModel):
    """Сообщение о результате служебной операции отчёта."""

    message: str = Field(description="Текст сообщения о результате операции")
