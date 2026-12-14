from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_current_user, require_admin
from app.api.schemas import CurrentUser
from app.modules.stays.schemas import (
    PaymentCreate,
    PaymentResponse,
    PaymentUpdate,
    ProvidedServiceCreate,
    ProvidedServiceResponse,
    ProvidedServiceUpdate,
    StayCreate,
    StayDetailsResponse,
    StayResponse,
    StayUpdate,
)
from app.modules.stays.service import IPaymentService, IProvidedServiceService, IStayService

stays_router = APIRouter(prefix="/stays", tags=["Проживания"])
provided_services_router = APIRouter(prefix="/provided-services", tags=["Оказанные услуги"])
payments_router = APIRouter(prefix="/payments", tags=["Платежи"])


@stays_router.get("/", response_model=list[StayResponse], summary="Список проживаний", description="Возвращает список проживаний гостей с пагинацией.")
@inject
async def get_stays(
    skip: int = Query(0, ge=0, description="Смещение выборки"),
    limit: int = Query(100, ge=1, le=1000, description="Максимальное число записей"),
    service: FromDishka[IStayService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> list[StayResponse]:
    stays = await service.get_all(skip, limit)
    return [StayResponse.model_validate(s) for s in stays]


@stays_router.get("/{stay_id}/details", response_model=StayDetailsResponse, summary="Проживание с услугами и платежами", description="Мастер-детальная форма: возвращает проживание, оказанные в его рамках услуги и платежи.")
@inject
async def get_stay_details(
    stay_id: int,
    service: FromDishka[IStayService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> StayDetailsResponse:
    stay = await service.get_details(stay_id)
    return StayDetailsResponse.model_validate(stay)


@stays_router.get("/{stay_id}", response_model=StayResponse, summary="Карточка проживания", description="Возвращает проживание по идентификатору.")
@inject
async def get_stay_by_id(
    stay_id: int,
    service: FromDishka[IStayService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> StayResponse:
    stay = await service.get_by_id(stay_id)
    return StayResponse.model_validate(stay)


@stays_router.post("/create", response_model=StayResponse, status_code=status.HTTP_201_CREATED, summary="Регистрация проживания", description="Заселяет гостя в номер. Триггер базы данных проверяет, чтобы число гостей не превышало вместимость номера.")
@inject
async def create_stay(
    data: StayCreate,
    service: FromDishka[IStayService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> StayResponse:
    stay = await service.create(data)
    return StayResponse.model_validate(stay)


@stays_router.patch("/{stay_id}", response_model=StayResponse, summary="Обновление проживания", description="Изменяет параметры проживания или оформляет выселение. Триггер базы данных проверяет корректность даты выезда.")
@inject
async def update_stay(
    stay_id: int,
    data: StayUpdate,
    service: FromDishka[IStayService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> StayResponse:
    stay = await service.update(stay_id, data)
    return StayResponse.model_validate(stay)


@stays_router.delete("/{stay_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Удаление проживания (администратор)", description="Удаляет проживание. Триггер базы данных очищает связанные услуги и пишет запись в журнал удалений.")
@inject
async def delete_stay(
    stay_id: int,
    service: FromDishka[IStayService] = None,
    _: CurrentUser = Depends(require_admin),
) -> None:
    await service.delete(stay_id)


@provided_services_router.get("/", response_model=list[ProvidedServiceResponse], summary="Список оказанных услуг", description="Возвращает оказанные услуги с возможностью фильтрации по проживанию.")
@inject
async def get_provided_services(
    stay_id: int | None = Query(None, description="Фильтр по идентификатору проживания"),
    skip: int = Query(0, ge=0, description="Смещение выборки"),
    limit: int = Query(100, ge=1, le=1000, description="Максимальное число записей"),
    service: FromDishka[IProvidedServiceService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> list[ProvidedServiceResponse]:
    records = await service.get_all(stay_id, skip, limit)
    return [ProvidedServiceResponse.model_validate(r) for r in records]


@provided_services_router.get("/{provided_service_id}", response_model=ProvidedServiceResponse, summary="Карточка оказанной услуги", description="Возвращает запись об оказанной услуге по идентификатору.")
@inject
async def get_provided_service_by_id(
    provided_service_id: int,
    service: FromDishka[IProvidedServiceService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> ProvidedServiceResponse:
    record = await service.get_by_id(provided_service_id)
    return ProvidedServiceResponse.model_validate(record)


@provided_services_router.post("/create", response_model=ProvidedServiceResponse, status_code=status.HTTP_201_CREATED, summary="Регистрация оказанной услуги", description="Добавляет услугу гостю в рамках проживания.")
@inject
async def create_provided_service(
    data: ProvidedServiceCreate,
    service: FromDishka[IProvidedServiceService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> ProvidedServiceResponse:
    record = await service.create(data)
    return ProvidedServiceResponse.model_validate(record)


@provided_services_router.patch("/{provided_service_id}", response_model=ProvidedServiceResponse, summary="Редактирование оказанной услуги", description="Изменяет количество или дату оказания услуги. Триггер базы данных проверяет попадание даты в период проживания.")
@inject
async def update_provided_service(
    provided_service_id: int,
    data: ProvidedServiceUpdate,
    service: FromDishka[IProvidedServiceService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> ProvidedServiceResponse:
    record = await service.update(provided_service_id, data)
    return ProvidedServiceResponse.model_validate(record)


@provided_services_router.delete("/{provided_service_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Удаление оказанной услуги", description="Удаляет запись об оказанной услуге.")
@inject
async def delete_provided_service(
    provided_service_id: int,
    service: FromDishka[IProvidedServiceService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> None:
    await service.delete(provided_service_id)


@payments_router.get("/", response_model=list[PaymentResponse], summary="Список платежей", description="Возвращает платежи с фильтрацией по проживанию или бронированию.")
@inject
async def get_payments(
    stay_id: int | None = Query(None, description="Фильтр по идентификатору проживания"),
    booking_id: int | None = Query(None, description="Фильтр по идентификатору бронирования"),
    skip: int = Query(0, ge=0, description="Смещение выборки"),
    limit: int = Query(100, ge=1, le=1000, description="Максимальное число записей"),
    service: FromDishka[IPaymentService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> list[PaymentResponse]:
    records = await service.get_all(stay_id, booking_id, skip, limit)
    return [PaymentResponse.model_validate(r) for r in records]


@payments_router.get("/{payment_id}", response_model=PaymentResponse, summary="Карточка платежа", description="Возвращает платёж по идентификатору.")
@inject
async def get_payment_by_id(
    payment_id: int,
    service: FromDishka[IPaymentService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> PaymentResponse:
    record = await service.get_by_id(payment_id)
    return PaymentResponse.model_validate(record)


@payments_router.post("/create", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED, summary="Регистрация платежа", description="Фиксирует платёж по проживанию или бронированию.")
@inject
async def create_payment(
    data: PaymentCreate,
    service: FromDishka[IPaymentService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> PaymentResponse:
    record = await service.create(data)
    return PaymentResponse.model_validate(record)


@payments_router.patch("/{payment_id}", response_model=PaymentResponse, summary="Редактирование платежа (администратор)", description="Корректирует сумму, способ оплаты или дату платежа.")
@inject
async def update_payment(
    payment_id: int,
    data: PaymentUpdate,
    service: FromDishka[IPaymentService] = None,
    _: CurrentUser = Depends(require_admin),
) -> PaymentResponse:
    record = await service.update(payment_id, data)
    return PaymentResponse.model_validate(record)


@payments_router.delete("/{payment_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Удаление платежа (администратор)", description="Удаляет запись о платеже.")
@inject
async def delete_payment(
    payment_id: int,
    service: FromDishka[IPaymentService] = None,
    _: CurrentUser = Depends(require_admin),
) -> None:
    await service.delete(payment_id)
