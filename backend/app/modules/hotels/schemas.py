from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class HotelCreate(BaseModel):
    """Данные для создания гостиницы."""

    name: str = Field(min_length=1, max_length=100, description="Название гостиницы")
    address: str | None = Field(None, max_length=200, description="Адрес гостиницы")
    rating: Decimal | None = Field(None, ge=0, le=9.9, description="Рейтинг гостиницы")
    stars: int | None = Field(None, ge=1, le=5, description="Количество звёзд")


class HotelUpdate(BaseModel):
    """Данные для обновления гостиницы."""

    name: str | None = Field(None, min_length=1, max_length=100, description="Название гостиницы")
    address: str | None = Field(None, max_length=200, description="Адрес гостиницы")
    rating: Decimal | None = Field(None, ge=0, le=9.9, description="Рейтинг гостиницы")
    stars: int | None = Field(None, ge=1, le=5, description="Количество звёзд")


class HotelAdminResponse(BaseModel):
    """Полная карточка гостиницы для администратора."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="Идентификатор гостиницы")
    name: str = Field(description="Название гостиницы")
    address: str | None = Field(description="Адрес гостиницы")
    rating: Decimal | None = Field(description="Рейтинг гостиницы")
    stars: int | None = Field(description="Количество звёзд")


class HotelUserResponse(BaseModel):
    """Сокращённая карточка гостиницы для сотрудника стойки регистрации."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="Идентификатор гостиницы")
    name: str = Field(description="Название гостиницы")
    address: str | None = Field(description="Адрес гостиницы")
    stars: int | None = Field(description="Количество звёзд")


HotelResponse = HotelAdminResponse | HotelUserResponse
