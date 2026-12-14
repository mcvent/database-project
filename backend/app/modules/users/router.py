from uuid import UUID

from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_current_user, require_admin
from app.api.schemas import CurrentUser
from app.modules.users.schemas import (
    ChangePassword,
    UserCreate,
    UserResponse,
    UserRoleUpdate,
    UserUpdate,
)
from app.modules.users.service import IUserService

router = APIRouter(prefix="/users", tags=["Пользователи"])


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Профиль текущего пользователя",
    description="Возвращает данные авторизованного пользователя, включая его роль.",
)
async def get_me(
    current_user: CurrentUser = Depends(get_current_user),
) -> UserResponse:
    return UserResponse.model_validate(current_user)


@router.patch(
    "/me",
    response_model=UserResponse,
    summary="Обновление профиля",
    description="Изменяет отображаемое имя текущего пользователя.",
)
@inject
async def update_me(
    data: UserUpdate,
    service: FromDishka[IUserService] = None,
    current_user: CurrentUser = Depends(get_current_user),
) -> UserResponse:
    user = await service.update_profile(current_user.id, data)
    return UserResponse.model_validate(user)


@router.post(
    "/me/password",
    response_model=UserResponse,
    summary="Смена пароля",
    description="Меняет пароль текущего пользователя после проверки старого пароля.",
)
@inject
async def change_password(
    data: ChangePassword,
    service: FromDishka[IUserService] = None,
    current_user: CurrentUser = Depends(get_current_user),
) -> UserResponse:
    user = await service.change_password(current_user.id, data.old_password, data.new_password)
    return UserResponse.model_validate(user)


@router.get(
    "/",
    response_model=list[UserResponse],
    summary="Список пользователей (администратор)",
    description="Возвращает список учётных записей. Доступен только администратору.",
)
@inject
async def get_users(
    skip: int = Query(0, ge=0, description="Смещение выборки"),
    limit: int = Query(100, ge=1, le=1000, description="Максимальное число записей"),
    service: FromDishka[IUserService] = None,
    _: CurrentUser = Depends(require_admin),
) -> list[UserResponse]:
    users = await service.get_all(skip, limit)
    return [UserResponse.model_validate(u) for u in users]


@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создание пользователя (администратор)",
    description="Создаёт учётную запись с ролью администратора или обычного пользователя.",
)
@inject
async def create_user(
    data: UserCreate,
    service: FromDishka[IUserService] = None,
    _: CurrentUser = Depends(require_admin),
) -> UserResponse:
    user = await service.create_by_admin(data)
    return UserResponse.model_validate(user)


@router.patch(
    "/{user_id}/access",
    response_model=UserResponse,
    summary="Изменение роли или активности (администратор)",
    description="Назначает роль admin/user или блокирует учётную запись. Нельзя заблокировать самого себя.",
)
@inject
async def update_user_access(
    user_id: UUID,
    data: UserRoleUpdate,
    service: FromDishka[IUserService] = None,
    current_user: CurrentUser = Depends(require_admin),
) -> UserResponse:
    user = await service.update_role_and_status(current_user.id, user_id, data)
    return UserResponse.model_validate(user)


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удаление пользователя (администратор)",
    description="Удаляет учётную запись. Администратор не может удалить собственную учётную запись.",
)
@inject
async def delete_user(
    user_id: UUID,
    service: FromDishka[IUserService] = None,
    current_user: CurrentUser = Depends(require_admin),
) -> None:
    await service.delete(current_user.id, user_id)
