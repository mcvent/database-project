from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.modules.rooms.schemas import RoomResponse


class RoomTypeCreate(BaseModel):
    """Данные для создания типа номера."""

    hotel_id: int = Field(gt=0, description="Идентификатор гостиницы")
    name: str = Field(min_length=1, max_length=100, description="Название типа номера")
    description: str | None = Field(None, description="Описание типа номера")


class RoomTypeUpdate(BaseModel):
    """Данные для обновления типа номера."""

    hotel_id: int | None = Field(None, gt=0, description="Идентификатор гостиницы")
    name: str | None = Field(None, min_length=1, max_length=100, description="Название типа номера")
    description: str | None = Field(None, description="Описание типа номера")


class RoomTypeAdminResponse(BaseModel):
    """Полная карточка типа номера для администратора."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="Идентификатор типа номера")
    hotel_id: int = Field(description="Идентификатор гостиницы")
    name: str = Field(description="Название типа номера")
    description: str | None = Field(description="Описание типа номера")


class RoomTypeUserResponse(BaseModel):
    """Сокращённая карточка типа номера для сотрудника."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="Идентификатор типа номера")
    hotel_id: int = Field(description="Идентификатор гостиницы")
    name: str = Field(description="Название типа номера")
    description: str | None = Field(description="Описание типа номера")


class RoomRateCreate(BaseModel):
    """Данные для создания тарифа на проживание."""

    room_type_id: int = Field(gt=0, description="Идентификатор типа номера")
    start_date: date = Field(description="Дата начала действия тарифа")
    end_date: date = Field(description="Дата окончания действия тарифа")
    price_per_night: Decimal = Field(gt=0, description="Цена за одну ночь")

    @model_validator(mode="after")
    def check_period(self) -> "RoomRateCreate":
        if self.start_date >= self.end_date:
            raise ValueError("Дата начала действия тарифа должна быть раньше даты окончания")
        return self


class RoomRateUpdate(BaseModel):
    """Данные для обновления тарифа на проживание."""

    room_type_id: int | None = Field(None, gt=0, description="Идентификатор типа номера")
    start_date: date | None = Field(None, description="Дата начала действия тарифа")
    end_date: date | None = Field(None, description="Дата окончания действия тарифа")
    price_per_night: Decimal | None = Field(None, gt=0, description="Цена за одну ночь")


class RoomRateResponse(BaseModel):
    """Полная карточка тарифа на проживание."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="Идентификатор тарифа")
    room_type_id: int = Field(description="Идентификатор типа номера")
    start_date: date = Field(description="Дата начала действия тарифа")
    end_date: date = Field(description="Дата окончания действия тарифа")
    price_per_night: Decimal = Field(description="Цена за одну ночь")


class RoomRateUserResponse(BaseModel):
    """Тариф на проживание без служебных идентификаторов."""

    model_config = ConfigDict(from_attributes=True)

    start_date: date = Field(description="Дата начала действия тарифа")
    end_date: date = Field(description="Дата окончания действия тарифа")
    price_per_night: Decimal = Field(description="Цена за одну ночь")


class RoomTypeDetailsResponse(BaseModel):
    """Мастер-детальная форма: тип номера, его номера и история тарифов."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="Идентификатор типа номера")
    hotel_id: int = Field(description="Идентификатор гостиницы")
    name: str = Field(description="Название типа номера")
    description: str | None = Field(description="Описание типа номера")
    rooms: list[RoomResponse] = Field(description="Номера данного типа")
    room_rates: list[RoomRateResponse] = Field(description="Тарифы данного типа номера")


RoomTypeResponse = RoomTypeAdminResponse | RoomTypeUserResponse
RoomRateFullResponse = RoomRateResponse | RoomRateUserResponse
