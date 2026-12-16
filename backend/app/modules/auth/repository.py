from datetime import datetime, timedelta, timezone
from typing import Protocol

from redis.asyncio import Redis
from redis.exceptions import RedisError

from app.core.exceptions import InternalServerErrorException, TooManyRequestsException
from app.modules.auth.schemas import RefreshTokenData

REFRESH_TOKEN_KEY_PREFIX = "refresh_token:"


class IRefreshTokenRepository(Protocol):
    """Интерфейс хранилища refresh-токенов."""

    async def save(self, jti: str, user_id: str, ttl_seconds: int) -> None: ...
    async def get(self, jti: str) -> RefreshTokenData | None: ...
    async def delete(self, jti: str) -> None: ...
    async def exists(self, jti: str) -> bool: ...


class RedisRefreshTokenRepository:
    """Хранилище refresh-токенов на основе Redis с автоматическим истечением TTL."""

    def __init__(self, redis: Redis):
        self._redis = redis

    def _make_key(self, jti: str) -> str:
        return f"{REFRESH_TOKEN_KEY_PREFIX}{jti}"

    async def save(self, jti: str, user_id: str, ttl_seconds: int) -> None:
        data = RefreshTokenData(
            user_id=user_id,
            expires_at=datetime.now(timezone.utc) + timedelta(seconds=ttl_seconds),
            created_at=datetime.now(timezone.utc),
        )
        try:
            await self._redis.set(self._make_key(jti), data.model_dump_json(), ex=ttl_seconds)
        except RedisError:
            raise InternalServerErrorException("Ошибка при сохранении токена обновления")

    async def get(self, jti: str) -> RefreshTokenData | None:
        try:
            raw = await self._redis.get(self._make_key(jti))
        except RedisError:
            raise InternalServerErrorException("Ошибка при получении токена обновления")
        if raw is None:
            return None
        return RefreshTokenData.model_validate_json(raw)

    async def delete(self, jti: str) -> None:
        try:
            await self._redis.delete(self._make_key(jti))
        except RedisError:
            raise InternalServerErrorException("Ошибка при удалении токена обновления")

    async def exists(self, jti: str) -> bool:
        try:
            return await self._redis.exists(self._make_key(jti)) == 1
        except RedisError:
            raise InternalServerErrorException("Ошибка при проверке токена обновления")


class LoginAttemptLimiter:
    """Ограничивает число неудачных попыток входа по паре «адрес + логин» через Redis."""

    MAX_ATTEMPTS = 5
    WINDOW_SECONDS = 300

    def __init__(self, redis: Redis):
        self._redis = redis

    def _make_key(self, client_ip: str, email_or_username: str) -> str:
        return f"login_attempts:{client_ip}:{email_or_username.lower()}"

    async def check_allowed(self, client_ip: str, email_or_username: str) -> None:
        attempts = await self._redis.get(self._make_key(client_ip, email_or_username))
        if attempts is not None and int(attempts) >= self.MAX_ATTEMPTS:
            raise TooManyRequestsException(
                "Слишком много неудачных попыток входа. Повторите через 5 минут"
            )

    async def register_failure(self, client_ip: str, email_or_username: str) -> None:
        key = self._make_key(client_ip, email_or_username)
        pipe = self._redis.pipeline(transaction=True)
        pipe.incr(key)
        pipe.expire(key, self.WINDOW_SECONDS, nx=True)
        await pipe.execute()

    async def reset(self, client_ip: str, email_or_username: str) -> None:
        await self._redis.delete(self._make_key(client_ip, email_or_username))
