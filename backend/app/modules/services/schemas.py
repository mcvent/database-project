from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ServiceCreate(BaseModel):
    """Данные для создания услуги."""

    name: str = Field(min_length=1, max_length=255, description="Название услуги")
    unit: str | None = Field(None, max_length=50, description="Единица измерения услуги")


class ServiceUpdate(BaseModel):
    """Данные для обновления услуги."""

    name: str | None = Field(None, min_length=1, max_length=255, description="Название услуги")
    unit: str | None = Field(None, max_length=50, description="Единица измерения услуги")


class ServiceAdminResponse(BaseModel):
    """Полная карточка услуги для администратора."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="Идентификатор услуги")
    name: str = Field(description="Название услуги")
    unit: str | None = Field(description="Единица измерения услуги")


class ServiceUserResponse(BaseModel):
    """Сокращённая карточка услуги для сотрудника."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="Идентификатор услуги")
    name: str = Field(description="Название услуги")
    unit: str | None = Field(description="Единица измерения услуги")


class ServiceRateCreate(BaseModel):
    """Данные для создания тарифа на услугу."""

    service_id: int = Field(gt=0, description="Идентификатор услуги")
    start_date: date = Field(description="Дата начала действия тарифа")
    end_date: date = Field(description="Дата окончания действия тарифа")
    price: Decimal = Field(ge=0, description="Цена за единицу услуги")

    @model_validator(mode="after")
    def check_period(self) -> "ServiceRateCreate":
        if self.start_date >= self.end_date:
            raise ValueError("Дата начала действия тарифа должна быть раньше даты окончания")
        return self


class ServiceRateUpdate(BaseModel):
    """Данные для обновления тарифа на услугу."""

    service_id: int | None = Field(None, gt=0, description="Идентификатор услуги")
    start_date: date | None = Field(None, description="Дата начала действия тарифа")
    end_date: date | None = Field(None, description="Дата окончания действия тарифа")
    price: Decimal | None = Field(None, ge=0, description="Цена за единицу услуги")


class ServiceRateResponse(BaseModel):
    """Полная карточка тарифа на услугу."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="Идентификатор тарифа")
    service_id: int = Field(description="Идентификатор услуги")
    start_date: date = Field(description="Дата начала действия тарифа")
    end_date: date = Field(description="Дата окончания действия тарифа")
    price: Decimal = Field(description="Цена за единицу услуги")


class ServiceRateUserResponse(BaseModel):
    """Тариф на услугу без служебных идентификаторов."""

    model_config = ConfigDict(from_attributes=True)

    service_name: str = Field(description="Название услуги")
    start_date: date = Field(description="Дата начала действия тарифа")
    end_date: date = Field(description="Дата окончания действия тарифа")
    price: Decimal = Field(description="Цена за единицу услуги")


class ActualServicePriceResponse(BaseModel):
    """Строка актуального прейскуранта услуг из представления БД."""

    service_name: str = Field(description="Название услуги")
    unit_of_measure: str | None = Field(description="Единица измерения")
    current_price: Decimal = Field(description="Актуальная цена за единицу")


ServiceResponse = ServiceAdminResponse | ServiceUserResponse
ServiceRateFullResponse = ServiceRateResponse | ServiceRateUserResponse
