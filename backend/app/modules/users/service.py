from typing import Protocol
from uuid import UUID

from app.core.exceptions import (
    CannotDeactivateSelfException,
    InvalidCredentialsException,
    UserEmailAlreadyExistsException,
    UserNotFoundException,
    UserUsernameAlreadyExistsException,
)
from app.core.security import get_password_hash, verify_password
from app.modules.users.models import User
from app.modules.users.repository import IUserRepository
from app.modules.users.schemas import UserCreate, UserRoleUpdate, UserUpdate


class IUserService(Protocol):
    """Интерфейс сервиса управления пользователями."""

    async def create_by_admin(self, data: UserCreate) -> User: ...
    async def get_by_id(self, user_id: UUID) -> User: ...
    async def get_all(self, skip: int = 0, limit: int = 100) -> list[User]: ...
    async def update_profile(self, user_id: UUID, data: UserUpdate) -> User: ...
    async def change_password(self, user_id: UUID, old_password: str, new_password: str) -> User: ...
    async def update_role_and_status(self, actor_id: UUID, user_id: UUID, data: UserRoleUpdate) -> User: ...
    async def delete(self, actor_id: UUID, user_id: UUID) -> None: ...


class UserService:
    """Бизнес-сценарии приложения для работы с учётными записями."""

    def __init__(self, repo: IUserRepository):
        self._repo = repo

    async def create_by_admin(self, data: UserCreate) -> User:
        if await self._repo.get_by_email(str(data.email)):
            raise UserEmailAlreadyExistsException(str(data.email))
        if await self._repo.get_by_username(data.username):
            raise UserUsernameAlreadyExistsException(data.username)

        user = User(
            email=str(data.email),
            username=data.username,
            password_hash=get_password_hash(data.password),
            role=data.role,
            name=data.name,
        )
        return await self._repo.create(user)

    async def get_by_id(self, user_id: UUID) -> User:
        user = await self._repo.get_by_id(user_id)
        if not user:
            raise UserNotFoundException(user_id=str(user_id))
        return user

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[User]:
        return await self._repo.get_all(skip, limit)

    async def update_profile(self, user_id: UUID, data: UserUpdate) -> User:
        user = await self.get_by_id(user_id)
        if data.name is not None:
            user.name = data.name
        return await self._repo.update(user)

    async def change_password(self, user_id: UUID, old_password: str, new_password: str) -> User:
        user = await self.get_by_id(user_id)
        if not verify_password(old_password, user.password_hash):
            raise InvalidCredentialsException()
        user.password_hash = get_password_hash(new_password)
        return await self._repo.update(user)

    async def update_role_and_status(self, actor_id: UUID, user_id: UUID, data: UserRoleUpdate) -> User:
        user = await self.get_by_id(user_id)
        if data.is_active is False and actor_id == user_id:
            raise CannotDeactivateSelfException()
        if data.role is not None:
            user.role = data.role
        if data.is_active is not None:
            user.is_active = data.is_active
        return await self._repo.update(user)

    async def delete(self, actor_id: UUID, user_id: UUID) -> None:
        if actor_id == user_id:
            raise CannotDeactivateSelfException()
        user = await self.get_by_id(user_id)
        await self._repo.delete(user.id)
