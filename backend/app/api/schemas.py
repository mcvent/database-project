from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class CurrentUser(BaseModel):
    """Данные текущего авторизованного пользователя из токена доступа."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(description="Идентификатор пользователя")
    email: str = Field(description="Электронная почта")
    username: str = Field(description="Логин")
    role: Literal["admin", "user"] = Field(description="Роль: admin или user")
    name: str | None = Field(default=None, description="Отображаемое имя")
    is_active: bool = Field(description="Активна ли учётная запись")
    created_at: datetime = Field(description="Дата создания")
    updated_at: datetime = Field(description="Дата последнего обновления")
