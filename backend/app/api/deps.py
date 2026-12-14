from dishka.integrations.fastapi import FromDishka, inject
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.api.schemas import CurrentUser
from app.core.exceptions import PermissionDeniedException
from app.modules.auth.service import IAuthService

oauth2_scheme = HTTPBearer(description="Введите JWT-токен доступа")


@inject
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(oauth2_scheme),
    auth_service: FromDishka[IAuthService] = None,
) -> CurrentUser:
    """Декодирует токен доступа и возвращает текущего пользователя."""
    user_model = await auth_service.get_user_from_token(credentials.credentials)
    return CurrentUser.model_validate(user_model)


async def require_admin(
    current_user: CurrentUser = Depends(get_current_user),
) -> CurrentUser:
    """Проверяет, что текущий пользователь обладает ролью администратора."""
    if current_user.role != "admin":
        raise PermissionDeniedException()
    return current_user
