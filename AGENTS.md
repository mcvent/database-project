# Правила разработки для ИИ-агентов

Проект — учебная информационная система «Гостиничная система»: бэкенд на FastAPI, база данных PostgreSQL и веб-интерфейс. Эталонный образец архитектуры и стиля кода — проект в папке `_ref/kanbanchik-backend/`. Исходные материалы лабораторных работ находятся в `_db_materials_/` (на диске папка с завершающим подчёркиванием), требования ТЗ — в `_db_materials_/text_of_tasks.txt`.

## 1. Стек технологий

- **Язык:** Python 3.11+ (асинхронный код, `async`/`await`, строгая типизация).
- **Веб-фреймворк:** FastAPI + Uvicorn.
- **База данных:** PostgreSQL 18 (образ `postgres:18-alpine`).
- **ORM и доступ к БД:** SQLAlchemy 2.0 (асинхронный движок `asyncpg`), миграции — Alembic.
- **Валидация и настройки:** Pydantic v2, `pydantic-settings`.
- **Внедрение зависимостей:** Dishka (`FromDishka`, `@inject`, провайдеры модулей).
- **Кэш / хранение refresh-токенов:** Redis (как в `_ref/`).
- **Контейнеризация:** Docker Compose (сервисы `postgres`, `redis`, `backend`, при необходимости `frontend`).
- **Тестирование:** `pytest`, `pytest-asyncio`, `httpx`, `factory_boy`.

## 2. Структура папок

```text
├── db/
│   └── init/                  # Автоинициализация PostgreSQL в Docker (строго по порядку 01–05)
├── backend/                   # FastAPI-приложение (структура повторяет _ref/kanbanchik-backend)
│   ├── app/
│   │   ├── main.py            # Фабрика create_app, lifespan, CORS, обработчики ошибок
│   │   ├── core/              # config.py, security.py, exceptions.py, di.py, redis.py
│   │   ├── db/                # base.py (AsyncEngine, Base = DeclarativeBase)
│   │   ├── api/               # deps.py, schemas.py, v1/__init__.py (сборка роутеров)
│   │   └── modules/           # Доменные модули: auth, users, hotels, rooms, clients, bookings, stays, reports
│   ├── migrations/            # Миграции Alembic (в т.ч. таблица пользователей для авторизации)
│   └── tests/                 # unit/, integration/, e2e/, conftest.py, factories.py
├── frontend/                  # Задел под фронтенд (React + TypeScript)
├── docs/                      # ARCHITECTURE.md, DB_CONTRACT.md, TASKS.md
├── _db_materials_/            # Исходные SQL-файлы лабораторных работ (не редактировать)
└── _ref/                      # Эталонный проект FastAPI (только для чтения и сверки)
```

Внутри каждого модуля `backend/app/modules/<имя_модуля>/` соблюдай набор файлов эталона:
- `router.py` — HTTP-эндпоинты (`APIRouter`), `@inject`, зависимость `FromDishka[IService]`, проверка токена через `Depends(get_current_user)`.
- `service.py` — интерфейс `Protocol` (`I...Service`) и реализация бизнес-сценария приложения.
- `repository.py` — интерфейс `Protocol` (`I...Repository`) и запросы SQLAlchemy через `AsyncSession`.
- `schemas.py` — схемы Pydantic `...Create`, `...Update`, `...Response` с `ConfigDict(from_attributes=True)`.
- `models.py` — модели SQLAlchemy 2.0 через `Mapped[...]` и `mapped_column(...)`.
- `provider.py` — Dishka `Provider` со `Scope.REQUEST` для связывания интерфейсов и реализаций.

## 3. Жёсткое правило: русский язык

В соответствии с ТЗ в пользовательской части и документации API **запрещён английский язык**:
1. Все тексты ошибок и исключений — **строго на русском языке** (сообщения триггеров PostgreSQL уже на русском — передавай их пользователю без перевода на английский).
2. Все описания в Swagger/OpenAPI (`summary`, `description`, `Field(description=...)`, теги роутеров, docstring-описания эндпоинтов) — **строго на русском языке**.
3. Все комментарии и docstring в коде Python, SQL, TypeScript и YAML — **строго на русском языке**.
4. Наименования таблиц, колонок, функций и переменных в коде — латиница (`snake_case` в Python/SQL, `PascalCase` для классов), но пользовательские подписи к ним — на русском.

## 4. Жёсткое правило: бизнес-логика в PostgreSQL

Бизнес-правила и инварианты данных реализованы в БД (`db/init/`) и **не дублируются на Python**:
- Проверка дат бронирования и проживания, лимита вместимости номера, дат оказания услуг — триггеры `BEFORE INSERT/UPDATE`.
- Автоматическое создание предоплаты при бронировании и компенсирующего возврата при отмене — триггеры `AFTER INSERT/UPDATE` на `bookings`.
- Запрет удаления клиента с активным проживанием и номера с историей проживаний — триггеры `BEFORE DELETE`.
- Каскадная очистка услуг и журналирование удаления проживания — триггер `AFTER DELETE` на `stays`.
- Ввод и изменение данных через представления (`view_new_booking`, `view_active_bookings`, `view_local_2_guests`) — триггеры `INSTEAD OF` и `WITH CHECK OPTION`.
- Расчёт стоимости проживания, счёта за услуги, категории клиента, свободных номеров и начисление бонусов — хранимые функции из `04_procedures.sql` (`SELECT get_stay_total_cost(...)`, `SELECT * FROM get_available_rooms(...)` и т. д.).

На стороне FastAPI разрешено: валидация формата входных данных Pydantic, проверка прав доступа (роль администратора/пользователя), вызов хранимых функций и представлений, преобразование ошибок БД в HTTP-ответы. Не переписывай SQL-формулы и проверки триггеров на Python.

## 5. Авторизация и роли (по образцу `_ref/`)

- Аутентификация — по схеме эталона `app/modules/auth/`:
  - Эндпоинты `POST /api/v1/auth/login`, `POST /api/v1/auth/refresh`, `POST /api/v1/auth/logout`.
  - Пароли хешируются через **Argon2id** (`app/core/security.py`).
  - Выдаётся пара **JWT access token** (короткоживущий) и **refresh token** (с `jti`, ротация при обновлении, хранение в Redis с TTL).
- Защита эндпоинтов: `HTTPBearer` + `get_current_user` в `app/api/deps.py`, возвращающая схему `CurrentUser`.
- Две роли согласно ТЗ (финальная задача, п. 1):
  - `admin` (администратор) — видит и редактирует всё, управляет справочниками и тарифами.
  - `user` (пользователь / сотрудник стойки регистрации) — видит и изменяет только данные, необходимые для ежедневной работы (бронирования, заселение/выселение, услуги, платежи, просмотр отчётов).
- Проверка роли выполняется через зависимости FastAPI (например, `require_admin`) с выбросом `PermissionDeniedException` (HTTP 403, текст на русском).

## 6. Обработка ошибок (по образцу `_ref/`)

- Все доменные ошибки наследуются от `BaseDomainException` (`status_code`, `detail`, `headers`) в `app/core/exceptions.py`.
- Используй готовые классы `BadRequestException` (400), `UnauthorizedException` (401), `ForbiddenException` (403), `NotFoundException` (404), `ConflictException` (409), `UnprocessableEntityException` (422) и создавай предметные наследники с русскими сообщениями (например, `BookingNotFoundException`, `RoomAlreadyOccupiedException`).
- Зарегистрированные в `app/main.py` обработчики:
  - `BaseDomainException` → `JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})`.
  - `IntegrityError` → HTTP 409 с русским описанием нарушения уникальности/связей.
  - Ошибки `RAISE EXCEPTION` из триггеров PostgreSQL (SQLSTATE `P0001`) → передавай текст исключения БД в поле `detail` (HTTP 400 или 409), чтобы пользователь увидел понятную причину отказа.
  - Непредвиденные `Exception` → HTTP 500 с нейтральным русским текстом «Внутренняя ошибка сервера».

## 7. Стиль кода и работа с БД

- Следуй стилю `_ref/kanbanchik-backend`: модульная архитектура, интерфейсы `Protocol`, внедрение зависимостей через Dishka, асинхронные сессии SQLAlchemy (`expire_on_commit=False`, `autoflush=False`).
- В моделях SQLAlchemy используй `lazy="raise"` для связей и явную загрузку (`selectinload`, `joinedload`) в репозиториях, чтобы избежать проблемы N+1.
- Коммиты транзакций выполняй в репозитории или сервисе единообразно с эталоном; при вызове изменяющих функций (`accrue_bonus_points`) или записи через представления следи за тем, чтобы сессия фиксировала изменения.
- Имена эндпоинтов и пагинация (`skip`, `limit` с `Query(...)`) — по аналогии с роутерами `_ref/`.
- Новый функционал покрывай unit- и integration-тестами в `backend/tests/` по образцу `_ref/kanbanchik-backend/tests/`.
- Полный контракт таблиц, представлений и функций БД смотри в `docs/DB_CONTRACT.md`, пошаговый план реализации — в `docs/TASKS.md`.
