from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class RefreshTokenData(BaseModel):
    """Данные refresh-токена, сохраняемые в Redis."""

    model_config = ConfigDict(extra="forbid")

    user_id: str
    expires_at: datetime
    created_at: datetime


class LoginRequest(BaseModel):
    """Запрос на вход в систему."""

    email_or_username: str = Field(
        min_length=1,
        max_length=100,
        description="Электронная почта или имя пользователя")
    password: str = Field(
        min_length=1,
        max_length=128,
        description="Пароль пользователя")


class RefreshRequest(BaseModel):
    """Запрос на обновление токенов или выход из системы."""

    refresh_token: str = Field(description="JWT-токен обновления")


class TokenResponse(BaseModel):
    """Пара выданных JWT-токенов."""

    access_token: str = Field(description="Токен доступа")
    refresh_token: str = Field(description="Токен обновления")
