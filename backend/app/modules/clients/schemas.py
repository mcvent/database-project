from datetime import date

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class ClientCreate(BaseModel):
    """Данные для создания клиента."""

    full_name: str = Field(min_length=1, max_length=255, description="ФИО клиента")
    phone: str | None = Field(None, max_length=50, description="Контактный телефон")
    passport: str | None = Field(None, max_length=50, description="Серия и номер паспорта")
    email: EmailStr | None = Field(None, description="Электронная почта клиента")
    birth_date: date | None = Field(None, description="Дата рождения клиента")


class ClientUpdate(BaseModel):
    """Данные для обновления карточки клиента."""

    full_name: str | None = Field(None, min_length=1, max_length=255, description="ФИО клиента")
    phone: str | None = Field(None, max_length=50, description="Контактный телефон")
    passport: str | None = Field(None, max_length=50, description="Серия и номер паспорта")
    email: EmailStr | None = Field(None, description="Электронная почта клиента")
    birth_date: date | None = Field(None, description="Дата рождения клиента")


class ClientResponse(BaseModel):
    """Карточка клиента."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="Идентификатор клиента")
    full_name: str = Field(description="ФИО клиента")
    phone: str | None = Field(description="Контактный телефон")
    passport: str | None = Field(description="Серия и номер паспорта")
    email: str | None = Field(description="Электронная почта клиента")
    birth_date: date | None = Field(description="Дата рождения клиента")
