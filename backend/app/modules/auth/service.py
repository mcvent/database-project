from datetime import timedelta
from typing import Protocol
from uuid import UUID

from uuid_extension import uuid7

from app.core.config import Settings
from app.core.exceptions import (
    InvalidCredentialsException,
    InvalidTokenException,
    RefreshTokenNotFoundException,
    UserInactiveException,
    UserNotFoundException,
)
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    verify_password,
)
from app.modules.auth.repository import IRefreshTokenRepository, LoginAttemptLimiter
from app.modules.users.models import User
from app.modules.users.repository import IUserRepository


class IAuthService(Protocol):
    """Интерфейс сервиса аутентификации."""

    async def login(self, email_or_username: str, password: str) -> dict[str, str]: ...
    async def refresh(self, refresh_token: str) -> dict[str, str]: ...
    async def logout(self, refresh_token: str) -> None: ...
    async def get_user_from_token(self, token: str) -> User: ...


class AuthService:
    """Реализация входа, ротации refresh-токенов и проверки JWT."""

    def __init__(
        self,
        user_repo: IUserRepository,
        refresh_repo: IRefreshTokenRepository,
        app_settings: Settings,
        limiter: LoginAttemptLimiter | None = None,

    ):
        self._user_repo = user_repo
        self._refresh_repo = refresh_repo
        self._settings = app_settings
        self._limiter = limiter

    async def _issue_tokens(self, user_id: str) -> dict[str, str]:
        jti = str(uuid7())
        refresh_ttl = self._settings.refresh_token_expire_days * 24 * 3600

        access_token = create_access_token(
            data={"sub": user_id},
            secret_key=self._settings.secret_key,
            expires_delta=timedelta(minutes=self._settings.access_token_expire_minutes),
            algorithm=self._settings.jwt_algorithm,
        )
        refresh_token = create_refresh_token(
            data={"sub": user_id, "jti": jti},
            secret_key=self._settings.secret_key,
            expires_delta=timedelta(days=self._settings.refresh_token_expire_days),
            algorithm=self._settings.jwt_algorithm,
        )
        await self._refresh_repo.save(jti, user_id, refresh_ttl)
        return {"access_token": access_token, "refresh_token": refresh_token}

    async def login(self, email_or_username: str, password: str, client_ip: str = "unknown") -> dict[str, str]:
        if self._limiter is not None:
            await self._limiter.check_allowed(client_ip, email_or_username)
        user = await self._user_repo.get_by_email_or_username(email_or_username)
        if not user or not verify_password(password, user.password_hash):
            if self._limiter is not None:
                await self._limiter.register_failure(client_ip, email_or_username)
            raise InvalidCredentialsException()
        if not user.is_active:
            raise UserInactiveException()
        if self._limiter is not None:
            await self._limiter.reset(client_ip, email_or_username)
        return await self._issue_tokens(str(user.id))

    async def refresh(self, refresh_token: str) -> dict[str, str]:
        payload = decode_token(refresh_token, self._settings.secret_key, self._settings.jwt_algorithm)
        jti = payload.get("jti")
        user_id = payload.get("sub")
        if not jti or not user_id:
            raise InvalidTokenException()

        token_data = await self._refresh_repo.get(jti)
        if token_data is None or token_data.user_id != user_id:
            raise RefreshTokenNotFoundException()

        user = await self._user_repo.get_by_id(UUID(user_id))
        if not user or not user.is_active:
            raise UserInactiveException()

        await self._refresh_repo.delete(jti)
        return await self._issue_tokens(user_id)

    async def logout(self, refresh_token: str) -> None:
        payload = decode_token(refresh_token, self._settings.secret_key, self._settings.jwt_algorithm)
        jti = payload.get("jti")
        if not jti:
            raise InvalidTokenException()
        await self._refresh_repo.delete(jti)

    async def get_user_from_token(self, token: str) -> User:
        payload = decode_token(token, self._settings.secret_key, self._settings.jwt_algorithm)
        user_id_str = payload.get("sub")
        if not user_id_str:
            raise InvalidTokenException()

        try:
            user_id = UUID(user_id_str)
        except ValueError:
            raise InvalidTokenException()

        user = await self._user_repo.get_by_id(user_id)
        if not user:
            raise UserNotFoundException(user_id=str(user_id))
        if not user.is_active:
            raise UserInactiveException()
        return user
