import re
from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


def validate_strong_password(value: str) -> str:
    """Проверяет сложность пароля и возвращает сообщения об ошибках на русском языке."""
    if not re.search(r"[a-zа-яё]", value):
        raise ValueError("Пароль должен содержать как минимум 1 строчную букву")
    if not re.search(r"[A-ZА-ЯЁ]", value):
        raise ValueError("Пароль должен содержать как минимум 1 заглавную букву")
    if not re.search(r"\d", value):
        raise ValueError("Пароль должен содержать как минимум 1 цифру")
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', value):
        raise ValueError("Пароль должен содержать как минимум 1 специальный символ")
    return value


class UserCreate(BaseModel):
    """Данные для создания пользователя администратором."""

    email: EmailStr = Field(description="Электронная почта пользователя")
    username: str = Field(
        min_length=3,
        max_length=30,
        pattern=r"^[a-zA-Z0-9_-]+$",
        description="Логин пользователя (латинские буквы, цифры, дефис и подчёркивание)",
    )
    password: str = Field(min_length=8, max_length=128, description="Пароль (не менее 8 символов)")
    role: Literal["admin", "user"] = Field(default="user", description="Роль: admin или user")
    name: str | None = Field(None, max_length=100, description="Отображаемое имя")

    @field_validator("password")
    @classmethod
    def check_password(cls, value: str) -> str:
        return validate_strong_password(value)


class UserUpdate(BaseModel):
    """Данные для обновления профиля текущего пользователя."""

    name: str | None = Field(None, max_length=100, description="Отображаемое имя")


class UserRoleUpdate(BaseModel):
    """Изменение роли или активности пользователя администратором."""

    role: Literal["admin", "user"] | None = Field(None, description="Новая роль пользователя")
    is_active: bool | None = Field(None, description="Признак активности учётной записи")


class ChangePassword(BaseModel):
    """Смена пароля текущим пользователем."""

    old_password: str = Field(description="Текущий пароль")
    new_password: str = Field(min_length=8, max_length=128, description="Новый пароль")

    @field_validator("new_password")
    @classmethod
    def check_new_password(cls, value: str) -> str:
        return validate_strong_password(value)


class UserResponse(BaseModel):
    """Публичные данные учётной записи пользователя."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(description="Идентификатор пользователя")
    email: str = Field(description="Электронная почта")
    username: str = Field(description="Логин")
    role: Literal["admin", "user"] = Field(description="Роль в системе")
    name: str | None = Field(description="Отображаемое имя")
    is_active: bool = Field(description="Активна ли учётная запись")
    created_at: datetime = Field(description="Дата создания")
    updated_at: datetime = Field(description="Дата последнего обновления")
