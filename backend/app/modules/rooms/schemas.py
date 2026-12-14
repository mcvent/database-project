from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class RoomCreate(BaseModel):
    """Данные для создания номера."""

    room_type_id: int = Field(gt=0, description="Идентификатор типа номера")
    room_number: str = Field(min_length=1, max_length=20, description="Номер комнаты")
    floor: int | None = Field(None, description="Этаж")
    capacity: int | None = Field(None, ge=1, description="Вместимость номера (число гостей)")
    area: Decimal | None = Field(None, ge=0, description="Площадь номера в квадратных метрах")


class RoomUpdate(BaseModel):
    """Данные для обновления номера."""

    room_type_id: int | None = Field(None, gt=0, description="Идентификатор типа номера")
    room_number: str | None = Field(None, min_length=1, max_length=20, description="Номер комнаты")
    floor: int | None = Field(None, description="Этаж")
    capacity: int | None = Field(None, ge=1, description="Вместимость номера (число гостей)")
    area: Decimal | None = Field(None, ge=0, description="Площадь номера в квадратных метрах")


class RoomResponse(BaseModel):
    """Карточка номера."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="Идентификатор номера")
    room_type_id: int = Field(description="Идентификатор типа номера")
    room_number: str = Field(description="Номер комнаты")
    floor: int | None = Field(description="Этаж")
    capacity: int | None = Field(description="Вместимость номера")
    area: Decimal | None = Field(description="Площадь номера")
