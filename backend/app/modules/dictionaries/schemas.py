from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class NameDictionaryCreate(BaseModel):
    """Данные для создания элемента именного справочника."""

    name: str = Field(min_length=1, max_length=100, description="Название записи")


class NameDictionaryUpdate(BaseModel):
    """Данные для обновления элемента именного справочника."""

    name: str | None = Field(None, min_length=1, max_length=100, description="Название записи")


class PaymentTypeCreate(BaseModel):
    """Данные для создания способа оплаты."""

    name: str = Field(min_length=1, max_length=50, description="Название способа оплаты")
    commision: Decimal | None = Field(None, ge=0, le=99.99, description="Комиссия в процентах")


class PaymentTypeUpdate(BaseModel):
    """Данные для обновления способа оплаты."""

    name: str | None = Field(None, min_length=1, max_length=50, description="Название способа оплаты")
    commision: Decimal | None = Field(None, ge=0, le=99.99, description="Комиссия в процентах")


class DictionaryAdminResponse(BaseModel):
    """Полный элемент именного справочника для администратора."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="Идентификатор записи")
    name: str = Field(description="Название записи")


class DictionaryUserResponse(BaseModel):
    """Сокращённый элемент именного справочника для сотрудника."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="Идентификатор записи")
    name: str = Field(description="Название записи")


class PaymentTypeAdminResponse(BaseModel):
    """Полная карточка способа оплаты для администратора, включая комиссию."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="Идентификатор способа оплаты")
    name: str = Field(description="Название способа оплаты")
    commision: Decimal | None = Field(description="Комиссия в процентах")


class PaymentTypeUserResponse(BaseModel):
    """Сокращённая карточка способа оплаты без комиссии."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="Идентификатор способа оплаты")
    name: str = Field(description="Название способа оплаты")


DictionaryResponse = DictionaryAdminResponse | DictionaryUserResponse
PaymentTypeResponse = PaymentTypeAdminResponse | PaymentTypeUserResponse
