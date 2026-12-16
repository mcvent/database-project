from typing import Any, Optional


class BaseDomainException(Exception):
    """Базовое доменное исключение с HTTP-статусом и сообщением на русском языке."""

    status_code: int = 400
    detail: str = "Ошибка выполнения операции"
    headers: Optional[dict[str, Any]] = None

    def __init__(self, detail: Optional[str] = None, headers: Optional[dict[str, Any]] = None) -> None:
        if detail is not None:
            self.detail = detail
        if headers is not None:
            self.headers = headers
        super().__init__(self.detail)


class BadRequestException(BaseDomainException):
    """400 — некорректный запрос или нарушение бизнес-правила."""

    status_code: int = 400


class UnauthorizedException(BaseDomainException):
    """401 — ошибка аутентификации."""

    status_code: int = 401
    headers: Optional[dict[str, Any]] = {"WWW-Authenticate": "Bearer"}


class ForbiddenException(BaseDomainException):
    """403 — недостаточно прав."""

    status_code: int = 403

class TooManyRequestsException(BaseDomainException):
    """429 — превышено допустимое число попыток входа."""

    status_code: int = 429

class NotFoundException(BaseDomainException):
    """404 — ресурс не найден."""

    status_code: int = 404


class ConflictException(BaseDomainException):
    """409 — конфликт данных или нарушение целостности."""

    status_code: int = 409


class UnprocessableEntityException(BaseDomainException):
    """422 — ошибка валидации входных данных."""

    status_code: int = 422


class InternalServerErrorException(BaseDomainException):
    """500 — внутренняя ошибка сервера."""

    status_code: int = 500


class TriggerBusinessRuleException(BadRequestException):
    """400 — бизнес-правило отклонено триггером PostgreSQL (SQLSTATE P0001)."""


class InvalidCredentialsException(UnauthorizedException):
    """Неверные учётные данные."""

    def __init__(self) -> None:
        super().__init__("Неверная почта, имя пользователя или пароль")


class TokenExpiredException(UnauthorizedException):
    """Срок действия токена истёк."""

    def __init__(self) -> None:
        super().__init__("Время жизни токена истекло")


class InvalidTokenException(UnauthorizedException):
    """Некорректный или поддельный токен."""

    def __init__(self) -> None:
        super().__init__("Неверный токен")


class RefreshTokenNotFoundException(UnauthorizedException):
    """Refresh-токен отсутствует или отозван."""

    def __init__(self) -> None:
        super().__init__("Токен обновления не найден или срок его действия истёк")


class UserInactiveException(UnauthorizedException):
    """Учётная запись деактивирована."""

    def __init__(self) -> None:
        super().__init__("Пользователь не активен")


class PermissionDeniedException(ForbiddenException):
    """Недостаточно прав для выполнения операции."""

    def __init__(self, detail: str = "Недостаточно прав для выполнения операции") -> None:
        super().__init__(detail)


class UserNotFoundException(NotFoundException):
    """Пользователь не найден."""

    def __init__(self, user_id: Optional[str] = None, username: Optional[str] = None) -> None:
        if user_id:
            super().__init__(f"Пользователь с идентификатором '{user_id}' не найден")
        elif username:
            super().__init__(f"Пользователь с именем '{username}' не найден")
        else:
            super().__init__("Пользователь не найден")


class UserEmailAlreadyExistsException(ConflictException):
    """Почта уже занята другим пользователем."""

    def __init__(self, email: str) -> None:
        super().__init__(f"Пользователь с почтой '{email}' уже существует")


class UserUsernameAlreadyExistsException(ConflictException):
    """Имя пользователя уже занято."""

    def __init__(self, username: str) -> None:
        super().__init__(f"Пользователь с именем '{username}' уже существует")


class CannotDeactivateSelfException(BadRequestException):
    """Запрет самоблокировки администратора."""

    def __init__(self) -> None:
        super().__init__("Нельзя деактивировать собственную учётную запись")


class HotelNotFoundException(NotFoundException):
    """Отель не найден."""

    def __init__(self, hotel_id: int) -> None:
        super().__init__(f"Отель с идентификатором {hotel_id} не найден")


class BookingStatusNotFoundException(NotFoundException):
    """Статус бронирования не найден."""

    def __init__(self, status_id: int) -> None:
        super().__init__(f"Статус бронирования с идентификатором {status_id} не найден")


class ServiceNotFoundException(NotFoundException):
    """Услуга не найдена."""

    def __init__(self, service_id: int) -> None:
        super().__init__(f"Услуга с идентификатором {service_id} не найдена")


class PaymentTypeNotFoundException(NotFoundException):
    """Способ оплаты не найден."""

    def __init__(self, payment_type_id: int) -> None:
        super().__init__(f"Способ оплаты с идентификатором {payment_type_id} не найден")


class PositionNotFoundException(NotFoundException):
    """Должность не найдена."""

    def __init__(self, position_id: int) -> None:
        super().__init__(f"Должность с идентификатором {position_id} не найдена")


class RoomTypeNotFoundException(NotFoundException):
    """Тип номера не найден."""

    def __init__(self, room_type_id: int) -> None:
        super().__init__(f"Тип номера с идентификатором {room_type_id} не найден")


class RoomRateNotFoundException(NotFoundException):
    """Тариф на проживание не найден."""

    def __init__(self, rate_id: int) -> None:
        super().__init__(f"Тариф на проживание с идентификатором {rate_id} не найден")


class ServiceRateNotFoundException(NotFoundException):
    """Тариф на услугу не найден."""

    def __init__(self, rate_id: int) -> None:
        super().__init__(f"Тариф на услугу с идентификатором {rate_id} не найден")


class RoomNotFoundException(NotFoundException):
    """Номер не найден."""

    def __init__(self, room_id: int) -> None:
        super().__init__(f"Номер с идентификатором {room_id} не найден")


class BookingNotFoundException(NotFoundException):
    """Бронирование не найдено."""

    def __init__(self, booking_id: int) -> None:
        super().__init__(f"Бронирование с идентификатором {booking_id} не найдено")


class ClientNotFoundException(NotFoundException):
    """Клиент не найден."""

    def __init__(self, client_id: int) -> None:
        super().__init__(f"Клиент с идентификатором {client_id} не найден")


class StayNotFoundException(NotFoundException):
    """Проживание не найдено."""

    def __init__(self, stay_id: int) -> None:
        super().__init__(f"Проживание с идентификатором {stay_id} не найдено")


class ProvidedServiceNotFoundException(NotFoundException):
    """Оказанная услуга не найдена."""

    def __init__(self, provided_service_id: int) -> None:
        super().__init__(f"Оказанная услуга с идентификатором {provided_service_id} не найдена")


class PaymentNotFoundException(NotFoundException):
    """Платёж не найден."""

    def __init__(self, payment_id: int) -> None:
        super().__init__(f"Платёж с идентификатором {payment_id} не найден")


class InvalidRatePeriodException(BadRequestException):
    """Некорректный период действия тарифа."""

    def __init__(self) -> None:
        super().__init__("Дата начала действия тарифа должна быть раньше даты окончания")
