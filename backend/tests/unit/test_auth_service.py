from datetime import datetime, timedelta, timezone
from uuid import UUID

import pytest
from jose import jwt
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
    get_password_hash,
)
from app.modules.auth.schemas import RefreshTokenData
from app.modules.auth.service import AuthService
from app.modules.users.models import User
from tests.constants import TEST_PASSWORD
from tests.factories import UserFactory


class FakeUserRepository:
    def __init__(self):
        self._users: dict[str, User] = {}

    async def get_by_id(self, user_id: UUID) -> User | None:
        return self._users.get(str(user_id))

    async def get_by_email_or_username(self, value: str) -> User | None:
        for user in self._users.values():
            if user.email == value or user.username == value:
                return user
        return None

    async def create(self, user: User) -> User:
        self._users[str(user.id)] = user
        return user


class FakeRefreshTokenRepository:
    def __init__(self):
        self._tokens: dict[str, dict] = {}

    async def save(self, jti: str, user_id: str, ttl_seconds: int) -> None:
        now = datetime.now(timezone.utc)
        self._tokens[jti] = {
            "user_id": user_id,
            "expires_at": now + timedelta(seconds=ttl_seconds),
            "created_at": now,
        }

    async def get(self, jti: str) -> RefreshTokenData | None:
        data = self._tokens.get(jti)
        return RefreshTokenData(**data) if data else None

    async def delete(self, jti: str) -> None:
        self._tokens.pop(jti, None)


@pytest.fixture
def test_settings():
    return Settings.model_construct(
        secret_key="test-secret-key",
        jwt_algorithm="HS256",
        access_token_expire_minutes=15,
        refresh_token_expire_days=7,
    )


@pytest.fixture
def fake_user_repo():
    return FakeUserRepository()


@pytest.fixture
def fake_refresh_repo():
    return FakeRefreshTokenRepository()


@pytest.fixture
def auth_service(fake_user_repo, fake_refresh_repo, test_settings):
    return AuthService(
        user_repo=fake_user_repo,
        refresh_repo=fake_refresh_repo,
        app_settings=test_settings,
    )


async def test_login_success_returns_tokens(auth_service, fake_user_repo, fake_refresh_repo, test_settings):
    user = UserFactory.build(password_hash=get_password_hash(TEST_PASSWORD))
    await fake_user_repo.create(user)

    tokens = await auth_service.login(user.email, TEST_PASSWORD)

    payload = decode_token(tokens["refresh_token"], test_settings.secret_key, test_settings.jwt_algorithm)
    token_data = await fake_refresh_repo.get(payload["jti"])
    assert token_data is not None
    assert token_data.user_id == str(user.id)


async def test_login_wrong_password_raises_invalid_credentials(auth_service, fake_user_repo):
    user = UserFactory.build(password_hash=get_password_hash(TEST_PASSWORD))
    await fake_user_repo.create(user)

    with pytest.raises(InvalidCredentialsException):
        await auth_service.login(user.email, "wrong")


async def test_refresh_rotates_token(auth_service, fake_user_repo, fake_refresh_repo, test_settings):
    user = UserFactory.build()
    await fake_user_repo.create(user)
    user_id = str(user.id)
    jti = "test-jti-1"
    await fake_refresh_repo.save(jti, user_id, 3600)

    refresh_token = create_refresh_token(
        data={"sub": user_id, "jti": jti},
        secret_key=test_settings.secret_key,
        expires_delta=timedelta(days=1),
        algorithm=test_settings.jwt_algorithm,
    )
    new_tokens = await auth_service.refresh(refresh_token)

    assert await fake_refresh_repo.get(jti) is None
    new_payload = decode_token(new_tokens["refresh_token"], test_settings.secret_key, test_settings.jwt_algorithm)
    assert new_payload["jti"] != jti
    assert await fake_refresh_repo.get(new_payload["jti"]) is not None


async def test_refresh_with_invalid_token_raises(auth_service):
    with pytest.raises(InvalidTokenException):
        await auth_service.refresh("invalid-token")


async def test_refresh_with_non_existing_jti_raises(auth_service, test_settings):
    token = create_refresh_token(
        data={"sub": str(uuid7()), "jti": "missing"},
        secret_key=test_settings.secret_key,
        expires_delta=timedelta(days=1),
        algorithm=test_settings.jwt_algorithm,
    )
    with pytest.raises(RefreshTokenNotFoundException):
        await auth_service.refresh(token)


async def test_logout_deletes_token(auth_service, fake_refresh_repo, test_settings):
    jti = "logout-jti"
    user_id = str(uuid7())
    await fake_refresh_repo.save(jti, user_id, 3600)
    token = create_refresh_token(
        data={"sub": user_id, "jti": jti},
        secret_key=test_settings.secret_key,
        expires_delta=timedelta(days=1),
        algorithm=test_settings.jwt_algorithm,
    )

    await auth_service.logout(token)
    assert await fake_refresh_repo.get(jti) is None


async def test_get_user_from_token_success(auth_service, fake_user_repo, test_settings):
    user = UserFactory.build(role="admin")
    await fake_user_repo.create(user)
    token = create_access_token(
        data={"sub": str(user.id)},
        secret_key=test_settings.secret_key,
        expires_delta=timedelta(minutes=15),
        algorithm=test_settings.jwt_algorithm,
    )
    retrieved = await auth_service.get_user_from_token(token)
    assert retrieved.id == user.id
    assert retrieved.role == "admin"


async def test_get_user_from_token_inactive_user_raises(auth_service, fake_user_repo, test_settings):
    user = UserFactory.build(is_active=False)
    await fake_user_repo.create(user)
    token = create_access_token(
        data={"sub": str(user.id)},
        secret_key=test_settings.secret_key,
        expires_delta=timedelta(minutes=15),
        algorithm=test_settings.jwt_algorithm,
    )
    with pytest.raises(UserInactiveException):
        await auth_service.get_user_from_token(token)


async def test_get_user_from_token_deleted_user_raises(auth_service, test_settings):
    token = create_access_token(
        data={"sub": str(uuid7())},
        secret_key=test_settings.secret_key,
        expires_delta=timedelta(minutes=15),
        algorithm=test_settings.jwt_algorithm,
    )
    with pytest.raises(UserNotFoundException):
        await auth_service.get_user_from_token(token)


async def test_get_user_from_token_without_jti_in_refresh_raises(auth_service, test_settings):
    token = jwt.encode({"sub": "some-user"}, test_settings.secret_key, algorithm=test_settings.jwt_algorithm)
    with pytest.raises(InvalidTokenException):
        await auth_service.refresh(token)
