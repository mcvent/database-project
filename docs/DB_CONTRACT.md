# Контракт базы данных «Гостиничная система»

Справочник описывает итоговую структуру БД после выполнения скриптов `db/init/01_schema.sql` – `db/init/05_seed.sql`. Все идентификаторы объектов — на латинице, данные и сообщения об ошибках — на русском языке. Скрипты проверены на чистом контейнере `postgres:18-alpine`.

## 1. Устранённые конфликты исходных лабораторных скриптов

| Конфликт в `_db_materials_` | Итоговое решение в `db/init/` |
|---|---|
| `clients`: `data_manipulation.sql` добавляет `email` и `birth_date`, а `clear_db.sql` удаляет их через `DROP COLUMN` | Колонки `email VARCHAR(100)` и `birth_date DATE` включены в итоговую схему через `ALTER TABLE` в `01_schema.sql` |
| `employees`: в `first_level_child_tables.sql` нет `hotel_id`, но `add_references.sql` и сид-данные используют эту колонку | Колонка `hotel_id INTEGER` добавлена в `01_schema.sql` с внешним ключом на `hotels(id)` (`ON DELETE RESTRICT`) |
| `payments`: в исходной таблице `stay_id NOT NULL` и нет `booking_id`, хотя триггеры темы 6 пишут предоплату по брони с `stay_id = NULL` | Выполнено `ALTER TABLE payments ALTER COLUMN stay_id DROP NOT NULL, ADD COLUMN booking_id INTEGER`; добавлен внешний ключ на `bookings(id)` (`ON DELETE CASCADE`) |
| `bookings`: `employee_id INTEGER NOT NULL` противоречило правилу `ON DELETE SET NULL` | Колонка `employee_id` допускает `NULL`, при удалении сотрудника его брони сохраняются с `employee_id = NULL` |
| `view_active_bookings`: в теме 5 — представление с JOIN, а в теме 6 оно пересоздано под триггеры `INSTEAD OF UPDATE/DELETE` | Оставлена финальная версия из темы 6 (`id, client_id, status_id, guests_count, prepayment`) |
| `task4_indexes.sql` и `task5.sql`: индексы и материализованное представление удалялись в конце замеров; в `gin_indexes.sql` был `COMMIT` и правка дублей | Создан чистый набор индексов без временных правок данных; дублирующиеся паспорта устранены в сид-данных |
| `task4.sql` и `clear_db.sql`: генерация 100 000 случайных строк и `TRUNCATE` в конце | Исключены; `05_seed.sql` содержит только осмысленные связанные данные, включая актуальные проживания |
| `mat_view_hotel_load` создаётся до загрузки данных | В конце `05_seed.sql` выполняется `REFRESH MATERIALIZED VIEW mat_view_hotel_load` |

## 2. Таблицы-справочники

Все первичные ключи — суррогатные `SERIAL` (автоинкремент).

### `hotels` — гостиницы сети
| Колонка | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `SERIAL` | PK | Идентификатор отеля |
| `name` | `VARCHAR(100)` | NOT NULL | Название отеля |
| `address` | `VARCHAR(200)` | — | Адрес |
| `rating` | `NUMERIC(2,1)` | — | Рейтинг (например, 4.8) |
| `stars` | `INTEGER` | — | Количество звёзд |

Связи: удаление отеля каскадно удаляет его типы номеров (`room_types`), а при наличии сотрудников (`employees`) блокируется (`RESTRICT`).

### `booking_statuses` — статусы бронирования
| Колонка | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `SERIAL` | PK | Идентификатор статуса |
| `name` | `VARCHAR(100)` | NOT NULL | Название («Ожидание приезда», «Реализована», «Отменена заказчиком», «Не приехал») |

Триггер `trg_after_update_bookings` ищет статус **по названию `'Отменена заказчиком'`**, поэтому переименовывать это значение нельзя без обновления функции.

### `services` — перечень услуг
| Колонка | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `SERIAL` | PK | Идентификатор услуги |
| `name` | `VARCHAR(255)` | NOT NULL | Название («Завтрак», «Трансфер», «Спа-процедура», «Прачечная», «Экскурсия») |
| `unit` | `VARCHAR(50)` | — | Единица измерения («шт», «км», «час», «кг») |

### `payment_types` — способы оплаты
| Колонка | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `SERIAL` | PK | Идентификатор способа оплаты |
| `name` | `VARCHAR(50)` | NOT NULL | Название («Наличные», «Банковская карта», «Безналичный расчет») |
| `commision` | `NUMERIC(4,2)` | — | Комиссия в процентах (название колонки сохранено из исходной схемы) |

### `positions` — должности сотрудников
| Колонка | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `SERIAL` | PK | Идентификатор должности |
| `name` | `VARCHAR(100)` | NOT NULL | Название («Администратор», «Горничная», «Менеджер», «Официант») |

### `room_types` — типы номеров
| Колонка | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `SERIAL` | PK | Идентификатор типа номера |
| `hotel_id` | `INTEGER` | NOT NULL, FK → `hotels.id` (`CASCADE`) | Отель, к которому относится тип номера |
| `name` | `VARCHAR(100)` | NOT NULL | Название («Люкс», «Стандарт», «Эконом», «Апартаменты») |
| `description` | `TEXT` | — | Описание номера |

### `room_rates` — тарифы на проживание
| Колонка | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `SERIAL` | PK | Идентификатор тарифа |
| `room_type_id` | `INTEGER` | NOT NULL, FK → `room_types.id` (`CASCADE`) | Тип номера |
| `start_date` | `DATE` | NOT NULL | Дата начала действия тарифа |
| `end_date` | `DATE` | NOT NULL | Дата окончания действия тарифа |
| `price_per_night` | `NUMERIC(8,2)` | NOT NULL | Цена за одну ночь |

Актуальным считается тариф, для которого `CURRENT_DATE BETWEEN start_date AND end_date`. В сид-данных есть 2 архивных тарифа за 2022 год и 7 актуальных.

### `service_rates` — тарифы на услуги
| Колонка | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `SERIAL` | PK | Идентификатор тарифа |
| `service_id` | `INTEGER` | NOT NULL, FK → `services.id` (`CASCADE`) | Услуга |
| `start_date` | `DATE` | NOT NULL | Начало действия тарифа |
| `end_date` | `DATE` | NOT NULL | Окончание действия тарифа |
| `price` | `NUMERIC(7,2)` | NOT NULL | Цена за единицу услуги |

## 3. Основные операционные и служебные таблицы

### `clients` — клиенты
| Колонка | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `SERIAL` | PK | Идентификатор клиента |
| `full_name` | `VARCHAR(255)` | NOT NULL | ФИО |
| `phone` | `VARCHAR(50)` | — | Телефон |
| `passport` | `VARCHAR(50)` | Уникальный индекс `idx_clients_passport` (допускает NULL) | Серия и номер паспорта; по нему ведётся ввод через `view_new_booking` |
| `email` | `VARCHAR(100)` | Индекс `idx_clients_email_btree` | Электронная почта |
| `birth_date` | `DATE` | — | Дата рождения |

Удаление клиента, у которого есть брони или проживания, ограничено (`ON DELETE RESTRICT`). Дополнительно триггер `trg_before_delete_clients` запрещает удалять клиента с незавершённым проживанием (`actual_check_out IS NULL`).

### `employees` — сотрудники
| Колонка | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `SERIAL` | PK | Идентификатор сотрудника |
| `position_id` | `INTEGER` | NOT NULL, FK → `positions.id` (`RESTRICT`) | Должность |
| `full_name` | `VARCHAR(255)` | NOT NULL | ФИО сотрудника |
| `phone` | `VARCHAR(50)` | — | Телефон |
| `hire_date` | `DATE` | — | Дата найма |
| `hotel_id` | `INTEGER` | FK → `hotels.id` (`RESTRICT`) | Отель, в котором работает сотрудник |

### `rooms` — физические номера
| Колонка | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `SERIAL` | PK | Идентификатор номера |
| `room_type_id` | `INTEGER` | NOT NULL, FK → `room_types.id` (`RESTRICT`) | Тип номера |
| `room_number` | `VARCHAR(20)` | NOT NULL | Номер комнаты («101», «201» и т. д.) |
| `floor` | `INTEGER` | — | Этаж |
| `capacity` | `INTEGER` | — | Вместимость (гостей); проверяется триггером при заселении |
| `area` | `NUMERIC(5,2)` | — | Площадь в м² |

### `room_photos` — фотографии номеров
| Колонка | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `SERIAL` | PK | Идентификатор фотографии |
| `room_id` | `INTEGER` | NOT NULL, FK → `rooms.id` (`CASCADE`) | Номер |
| `photo_url` | `VARCHAR(500)` | NOT NULL | Ссылка на изображение |
| `upload_date` | `DATE` | — | Дата загрузки |
| `size` | `INTEGER` | — | Размер файла в байтах |

### `bookings` — бронирования
| Колонка | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `SERIAL` | PK | Идентификатор брони |
| `client_id` | `INTEGER` | NOT NULL, FK → `clients.id` (`RESTRICT`) | Клиент |
| `room_type_id` | `INTEGER` | NOT NULL, FK → `room_types.id` (`RESTRICT`) | Желаемый тип номера |
| `status_id` | `INTEGER` | NOT NULL, FK → `booking_statuses.id` (`RESTRICT`) | Статус брони |
| `employee_id` | `INTEGER` | FK → `employees.id` (`SET NULL`) | Сотрудник, оформивший бронь |
| `booking_date` | `DATE` | — | Дата оформления брони |
| `check_in_date` | `DATE` | — | Плановая дата заезда (должна быть строго раньше `check_out_date`) |
| `check_out_date` | `DATE` | — | Плановая дата выезда |
| `guests_count` | `INTEGER` | — | Количество гостей |
| `prepayment` | `NUMERIC(9,2)` | — | Сумма предоплаты |

**Поведение триггеров:**
- `BEFORE INSERT` проверяет `check_in_date < check_out_date`.
- `AFTER INSERT` при `prepayment > 0` автоматически создаёт строку в `payments` с `booking_id = NEW.id` и `stay_id = NULL` (первый способ оплаты из `payment_types` по `id`).
- `AFTER UPDATE` при переходе в статус «Отменена заказчиком» создаёт компенсирующий платёж с суммой `-OLD.prepayment`.

### `stays` — проживания (заселения и выселения)
| Колонка | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `SERIAL` | PK | Идентификатор проживания |
| `client_id` | `INTEGER` | NOT NULL, FK → `clients.id` (`RESTRICT`) | Проживающий клиент |
| `room_id` | `INTEGER` | NOT NULL, FK → `rooms.id` (`RESTRICT`) | Конкретный номер |
| `booking_id` | `INTEGER` | UNIQUE, FK → `bookings.id` (`SET NULL`) | Бронь (может быть NULL при заселении без брони) |
| `actual_check_in` | `DATE` | NOT NULL | Фактическая дата заезда |
| `actual_check_out` | `DATE` | — | Фактическая дата выезда; `NULL` означает, что гость ещё в отеле |
| `days_count` | `INTEGER` | — | Количество оплачиваемых ночей |
| `guests_count` | `INTEGER` | — | Фактическое количество гостей (не больше `rooms.capacity`) |

**Поведение триггеров:**
- `BEFORE INSERT` проверяет вместимость номера (`trg_before_insert_stays_check_guests`, в оригинале `insert_trig1`).
- `BEFORE UPDATE` запрещает дату выезда, равную или меньшую даты заезда.
- `AFTER DELETE` удаляет связанные `provided_services` и пишет запись в `deletion_log`. Если по проживанию есть платежи (`payments.stay_id ON DELETE RESTRICT`), удаление блокируется внешним ключом.

### `provided_services` — оказанные услуги
| Колонка | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `SERIAL` | PK | Идентификатор записи |
| `stay_id` | `INTEGER` | NOT NULL, FK → `stays.id` (`CASCADE`) | Проживание |
| `service_id` | `INTEGER` | NOT NULL, FK → `services.id` (`RESTRICT`) | Услуга |
| `quantity` | `INTEGER` | NOT NULL | Количество единиц |
| `date` | `DATE` | — | Дата оказания (при UPDATE проверяется попадание в период проживания) |

### `payments` — платежи и возвраты
| Колонка | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `SERIAL` | PK | Идентификатор платежа |
| `stay_id` | `INTEGER` | FK → `stays.id` (`RESTRICT`), допускает `NULL` | Проживание (заполняется для оплат проживания) |
| `booking_id` | `INTEGER` | FK → `bookings.id` (`CASCADE`), допускает `NULL` | Бронь (заполняется для предоплат и возвратов) |
| `payment_type_id` | `INTEGER` | NOT NULL, FK → `payment_types.id` (`RESTRICT`) | Способ оплаты |
| `amount` | `NUMERIC(10,2)` | NOT NULL | Сумма (отрицательная — возврат при отмене брони) |
| `date` | `DATE` | — | Дата операции |

### `reviews` — отзывы гостей
| Колонка | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `SERIAL` | PK | Идентификатор отзыва |
| `stay_id` | `INTEGER` | NOT NULL, UNIQUE, FK → `stays.id` (`CASCADE`) | Одно проживание — не более одного отзыва |
| `client_id` | `INTEGER` | NOT NULL, FK → `clients.id` (`CASCADE`) | Автор отзыва |
| `rating` | `INTEGER` | — | Оценка (от 1 до 5) |
| `text` | `TEXT` | — | Текст отзыва; по нему построен GIN-индекс `to_tsvector('russian', text)` |
| `date` | `DATE` | — | Дата отзыва |

### Служебные таблицы
- **`deletion_log`** (`id`, `table_name VARCHAR(50)`, `record_id INTEGER`, `deleted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP`) — журнал удалённых проживаний, заполняется триггером `trg_after_delete_stays`.
- **`client_bonuses`** (`id`, `client_id FK → clients.id ON DELETE CASCADE`, `stay_id FK → stays.id ON DELETE CASCADE`, `points INTEGER`, `accrued_at DATE DEFAULT CURRENT_DATE`) — бонусные баллы лояльности, начисляемые функцией `accrue_bonus_points`.

## 4. Представления (`03_views.sql`) и ввод данных по п. 6 ТЗ

Всего создано **7 представлений**: 6 обычных и 1 материализованное. Все представления задействованы в приложении: одни служат экранными отчётами, другие — каналами ввода и изменения данных (финальное ТЗ, п. 6).

| Представление | Источник и назначение | Обновляемость и роль во вводе (п. 6 ТЗ) |
|---|---|---|
| **`view_new_booking`** | `bookings JOIN clients`. Поля: `booking_id`, `client_passport`, `room_type_id`, `status_id`, `employee_id`, `check_in_date`, `check_out_date`, `guests_count`, `prepayment` | **Основная форма ввода новой брони.** Триггер `INSTEAD OF INSERT` (`trg_instead_of_insert_booking`) принимает паспорт клиента вместо `client_id`, проверяет его существование и вставляет строку в `bookings` с `booking_date = CURRENT_DATE`. Триггер таблицы автоматически создаёт предоплату |
| **`view_active_bookings`** | Финальная версия из темы 6: активные брони (`status = 'Ожидание приезда'`). Поля: `id`, `client_id`, `status_id`, `guests_count`, `prepayment` | **Форма редактирования и отмены брони.** Триггер `INSTEAD OF UPDATE` разрешает менять только `status_id` и `guests_count` (запрещает смену клиента). Триггер `INSTEAD OF DELETE` выполняет мягкую отмену: переводит бронь в статус «Отменена заказчиком», что запускает возврат предоплаты |
| **`view_local_2_guests`** (на базе `view_base_active_bookings`) | Базовое представление активных броней (`status_id = 1`) с фильтром `guests_count = 2` и **`WITH CASCADED CHECK OPTION`** | **Обновляемое представление со сквозной проверкой условий.** Позволяет вставлять и изменять брони через одну таблицу `bookings`, но отклоняет строки, где `guests_count <> 2` ИЛИ `status_id <> 1` (в отличие от `LOCAL CHECK OPTION`, которое проверяло бы только число гостей). Поля дат в это представление не входят, поэтому для полноценного ввода брони с датами используется `view_new_booking` |
| **`view_actual_services_prices`** | `services JOIN service_rates` по текущей дате. Поля: `service_name`, `unit_of_measure`, `current_price` | Только чтение. Экранный отчёт «Прейскурант услуг» |
| **`view_current_guests`** | `stays JOIN clients JOIN rooms JOIN room_types JOIN hotels`, где `CURRENT_DATE` попадает в период проживания (с учётом `COALESCE(actual_check_out, CURRENT_DATE)`). Поля: `hotel_name`, `room_number`, `client_name`, `client_phone`, `actual_check_in`, `actual_check_out` | Только чтение (JOIN нескольких таблиц). Экранный отчёт «Список проживающих на момент времени». В сид-данных возвращает 2 актуальных проживания |
| **`view_base_active_bookings`** | Базовое представление активных броней без проверки условия на вставку. Поля: `id`, `client_id`, `room_type_id`, `status_id`, `employee_id`, `guests_count`, `prepayment` | Служебная основа для `view_local_2_guests`; напрямую во фронтенде не используется |
| **`mat_view_hotel_load`** | Материализованное представление: `hotels JOIN room_types JOIN rooms JOIN stays`, группировка по отелю и типу номера. Поля: `hotel_name`, `room_type_name`, `total_stays`, `avg_days`, `total_days`. Индекс: `idx_mat_hotel_load_name (hotel_name)` | Только чтение. Экранный отчёт «Загрузка и статистика проживаний по типам номеров». Требует периодического `REFRESH MATERIALIZED VIEW mat_view_hotel_load` |

## 5. Индексы и триггеры (сводка)

**Индексы (`02_indexes_and_triggers.sql` и `03_views.sql`):**
- `idx_clients_email_btree` — B-Tree по `clients(email)`;
- `idx_clients_passport` — уникальный B-Tree по `clients(passport)`;
- `idx_bookings_status_date` — составной B-Tree по `bookings(status_id, check_in_date)`;
- `idx_stays_month_btree` — B-Tree по выражению `extract(month FROM stays.actual_check_in)`;
- `idx_payments_cover` — покрывающий B-Tree `payments(date) INCLUDE (id, amount)`;
- `idx_bookings_partial_cover` — частичный покрывающий B-Tree `bookings(guests_count) INCLUDE (id, prepayment) WHERE status_id = 1`;
- `idx_reviews_gin` — GIN по `to_tsvector('russian', reviews.text)` для полнотекстового поиска;
- `idx_payments_booking_id`, `idx_payments_stay_id` — вспомогательные B-Tree по внешним ключам платежей;
- `idx_mat_hotel_load_name` — B-Tree по `mat_view_hotel_load(hotel_name)`.

**Триггеры:**
| Событие | Таблица / представление | Функция | Бизнес-действие |
|---|---|---|---|
| `BEFORE INSERT` | `bookings` | `trg_before_insert_bookings_check_dates` | Дата заезда должна быть раньше даты выезда |
| `AFTER INSERT` | `bookings` | `trg_after_insert_booking` | Компенсирующее действие: автосоздание предоплаты в `payments` |
| `BEFORE INSERT` | `stays` | `check_count_of_guests` | Запрет превышения вместимости номера |
| `BEFORE UPDATE` | `stays` | `trg_before_update_stays` | Контроль корректности даты выезда |
| `AFTER UPDATE` | `bookings` | `trg_after_update_bookings` | Компенсирующий возврат предоплаты при отмене брони |
| `BEFORE UPDATE` | `provided_services` | `trg_before_update_services_check_date` | Дата услуги внутри периода проживания |
| `BEFORE DELETE` | `clients` | `trg_before_delete_clients` | Запрет удаления проживающего сейчас клиента |
| `BEFORE DELETE` | `rooms` | `trg_before_delete_rooms` | Запрет удаления номера с историей проживаний |
| `AFTER DELETE` | `stays` | `trg_after_delete_stays` | Компенсирующая очистка `provided_services` и запись в `deletion_log` |
| `INSTEAD OF INSERT` | `view_new_booking` | `trg_instead_of_insert_booking` | Поиск клиента по паспорту и создание брони |
| `INSTEAD OF UPDATE` | `view_active_bookings` | `trg_instead_of_update_bookings` | Изменение статуса и числа гостей без смены клиента |
| `INSTEAD OF DELETE` | `view_active_bookings` | `trg_instead_of_delete_bookings` | Отмена брони вместо физического удаления |

## 6. Хранимые функции (`04_procedures.sql`) для экранных отчётов (п. 5 ТЗ)

Все 5 функций темы 7 используются в бэкенде для генерации экранных отчётов и операций. Вызов из SQLAlchemy выполняется через `text("SELECT ...")` с параметрами; для функции, изменяющей данные (`accrue_bonus_points`), требуется фиксация транзакции (`COMMIT`).

### 6.1. `get_stay_total_cost(p_stay_id INT) RETURNS NUMERIC`
- **Назначение:** итоговая стоимость проживания (`days_count × актуальная цена за ночь`) плюс стоимость всех оказанных услуг (`Σ quantity × актуальная цена услуги`). Если данных нет — возвращает `0`.
- **Пример вызова:** `SELECT get_stay_total_cost(:stay_id) AS total_cost;`
- **Результат для проживания № 1 из сид-данных:** `63250.00`.
- **Примечание:** цены берутся по тарифам, актуальным на `CURRENT_DATE`.

### 6.2. `get_client_category(p_client_id INT, p_vip_threshold INT DEFAULT 5, p_gold_threshold INT DEFAULT 3) RETURNS TEXT`
- **Назначение:** категория лояльности по количеству завершённых проживаний (`actual_check_out IS NOT NULL`). Содержит ветвление `IF / ELSIF / ELSE`.
- **Возвращаемые значения:** `'VIP'` (от `p_vip_threshold`), `'Gold'` (от `p_gold_threshold`), `'Standard'` (остальные).
- **Пример вызова:** `SELECT get_client_category(:client_id, :vip_threshold, :gold_threshold) AS category;`
- **Результат для клиентов из сид-данных:** Иванов (5 завершённых проживаний) → `'VIP'`, Сидоров (1) → `'Standard'`.

### 6.3. `get_available_rooms(p_hotel_id INT, p_check_in DATE, p_check_out DATE) RETURNS SETOF room_info`
- **Тип `room_info`:** `(room_id INT, room_number VARCHAR, room_type_name VARCHAR, capacity INT, price_per_night NUMERIC)`.
- **Назначение:** список свободных номеров выбранного отеля на заданные даты по актуальному тарифу. Пересечение дат проверяется через `daterange(...) && daterange(...)`; для проживания с открытой датой выезда (`actual_check_out IS NULL`) верхняя граница считается бесконечной.
- **Пример вызова:** `SELECT * FROM get_available_rooms(:hotel_id, :check_in, :check_out);`

### 6.4. `get_stay_invoice(p_stay_id INT) RETURNS TABLE (service_name VARCHAR, quantity INT, price NUMERIC, total NUMERIC)`
- **Назначение:** детализация счёта за услуги, оказанные в рамках конкретного проживания (по актуальному прейскуранту).
- **Пример вызова:** `SELECT * FROM get_stay_invoice(:stay_id);`
- **Результат для проживания № 1:** «Завтрак» — 5 × 500 = 2500; «Трансфер» — 15 × 50 = 750.

### 6.5. `accrue_bonus_points(p_percent NUMERIC) RETURNS INT`
- **Назначение:** массовое начисление бонусных баллов за все завершённые проживания. Реализована на PL/pgSQL с циклом `FOR ... LOOP`: для каждого проживания считается `ROUND(стоимость_проживания × p_percent / 100)` и добавляется строка в `client_bonuses`.
- **Возвращаемое поле:** общее количество начисленных баллов (в сид-данных при вызове `accrue_bonus_points(3)` — `12225`).
- **Пример вызова:** `SELECT accrue_bonus_points(:percent) AS total_accrued_points;`
- **Особенность:** функция изменяет данные и не является идемпотентной — повторный вызов создаст новые записи начислений. Вызов доступен только администратору, после выполнения сессия БД фиксируется (`await session.commit()`).
