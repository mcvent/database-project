-- 01_schema.sql
-- Итоговая согласованная схема БД «Гостиничная система».
-- Консолидирует DDL из лабораторных работ и устраняет конфликты:
--   * clients: поля email и birth_date сохранены в итоговой структуре;
--   * employees: добавлена колонка hotel_id, связанная с hotels;
--   * bookings: employee_id допускает NULL для корректной работы ON DELETE SET NULL;
--   * payments: stay_id допускает NULL, добавлена колонка booking_id для предоплат по броням;
--   * добавлены служебные таблицы deletion_log и client_bonuses из тем 6 и 7.

-- ============================================
-- 1. Родительские таблицы (справочники)
-- ============================================

CREATE TABLE hotels (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    address VARCHAR(200),
    rating NUMERIC(2, 1),
    stars INTEGER
);

CREATE TABLE booking_statuses (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL
);

CREATE TABLE clients (
    id SERIAL PRIMARY KEY,
    full_name VARCHAR(255) NOT NULL,
    phone VARCHAR(50),
    passport VARCHAR(50)
);

CREATE TABLE services (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    unit VARCHAR(50)
);

CREATE TABLE payment_types (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    commision NUMERIC(4, 2)
);

CREATE TABLE positions (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL
);

-- ============================================
-- 2. Таблицы-подчинённые 1-го уровня
-- ============================================

CREATE TABLE room_types (
    id SERIAL PRIMARY KEY,
    hotel_id INTEGER NOT NULL,
    name VARCHAR(100) NOT NULL,
    description TEXT
);

CREATE TABLE employees (
    id SERIAL PRIMARY KEY,
    position_id INTEGER NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    phone VARCHAR(50),
    hire_date DATE
);

CREATE TABLE room_rates (
    id SERIAL PRIMARY KEY,
    room_type_id INTEGER NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    price_per_night NUMERIC(8, 2) NOT NULL
);

CREATE TABLE service_rates (
    id SERIAL PRIMARY KEY,
    service_id INTEGER NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    price NUMERIC(7, 2) NOT NULL
);

-- ============================================
-- 3. Таблицы-подчинённые 2-го уровня
-- ============================================

CREATE TABLE rooms (
    id SERIAL PRIMARY KEY,
    room_type_id INTEGER NOT NULL,
    room_number VARCHAR(20) NOT NULL,
    floor INTEGER,
    capacity INTEGER,
    area NUMERIC(5, 2)
);

CREATE TABLE room_photos (
    id SERIAL PRIMARY KEY,
    room_id INTEGER NOT NULL,
    photo_url VARCHAR(500) NOT NULL,
    upload_date DATE,
    size INTEGER
);

CREATE TABLE bookings (
    id SERIAL PRIMARY KEY,
    client_id INTEGER NOT NULL,
    room_type_id INTEGER NOT NULL,
    status_id INTEGER NOT NULL,
    employee_id INTEGER,
    booking_date DATE,
    check_in_date DATE,
    check_out_date DATE,
    guests_count INTEGER,
    prepayment NUMERIC(9, 2)
);

-- ============================================
-- 4. Таблицы-подчинённые 3-го уровня
-- ============================================

CREATE TABLE stays (
    id SERIAL PRIMARY KEY,
    client_id INTEGER NOT NULL,
    room_id INTEGER NOT NULL,
    booking_id INTEGER UNIQUE,
    actual_check_in DATE NOT NULL,
    actual_check_out DATE,
    days_count INTEGER,
    guests_count INTEGER
);

CREATE TABLE provided_services (
    id SERIAL PRIMARY KEY,
    stay_id INTEGER NOT NULL,
    service_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    date DATE
);

CREATE TABLE payments (
    id SERIAL PRIMARY KEY,
    stay_id INTEGER NOT NULL,
    payment_type_id INTEGER NOT NULL,
    amount NUMERIC(10, 2) NOT NULL,
    date DATE
);

CREATE TABLE reviews (
    id SERIAL PRIMARY KEY,
    stay_id INTEGER NOT NULL UNIQUE,
    client_id INTEGER NOT NULL,
    rating INTEGER,
    text TEXT,
    date DATE
);

-- ============================================
-- 5. Служебные таблицы (темы 6 и 7)
-- ============================================

CREATE TABLE deletion_log (
    id SERIAL PRIMARY KEY,
    table_name VARCHAR(50),
    record_id INTEGER,
    deleted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE client_bonuses (
    id SERIAL PRIMARY KEY,
    client_id INTEGER,
    stay_id INTEGER,
    points INTEGER,
    accrued_at DATE DEFAULT CURRENT_DATE
);

-- ============================================
-- 6. Итоговые изменения структуры (ALTER TABLE)
-- ============================================

ALTER TABLE clients
    ADD COLUMN email VARCHAR(100),
    ADD COLUMN birth_date DATE;

ALTER TABLE employees
    ADD COLUMN hotel_id INTEGER;

ALTER TABLE payments
    ALTER COLUMN stay_id DROP NOT NULL,
    ADD COLUMN booking_id INTEGER;

-- ============================================
-- 7. Внешние ключи (FOREIGN KEY)
-- ============================================

ALTER TABLE room_types
    ADD CONSTRAINT fk_room_types_hotel
    FOREIGN KEY (hotel_id) REFERENCES hotels (id) ON DELETE CASCADE;

ALTER TABLE employees
    ADD CONSTRAINT fk_employees_position
    FOREIGN KEY (position_id) REFERENCES positions (id) ON DELETE RESTRICT;

ALTER TABLE employees
    ADD CONSTRAINT fk_employees_hotel
    FOREIGN KEY (hotel_id) REFERENCES hotels (id) ON DELETE RESTRICT;

ALTER TABLE room_rates
    ADD CONSTRAINT fk_room_rates_room_type
    FOREIGN KEY (room_type_id) REFERENCES room_types (id) ON DELETE CASCADE;

ALTER TABLE service_rates
    ADD CONSTRAINT fk_service_rates_service
    FOREIGN KEY (service_id) REFERENCES services (id) ON DELETE CASCADE;

ALTER TABLE rooms
    ADD CONSTRAINT fk_rooms_room_type
    FOREIGN KEY (room_type_id) REFERENCES room_types (id) ON DELETE RESTRICT;

ALTER TABLE room_photos
    ADD CONSTRAINT fk_room_photos_room
    FOREIGN KEY (room_id) REFERENCES rooms (id) ON DELETE CASCADE;

ALTER TABLE bookings
    ADD CONSTRAINT fk_bookings_client
    FOREIGN KEY (client_id) REFERENCES clients (id) ON DELETE RESTRICT;

ALTER TABLE bookings
    ADD CONSTRAINT fk_bookings_room_type
    FOREIGN KEY (room_type_id) REFERENCES room_types (id) ON DELETE RESTRICT;

ALTER TABLE bookings
    ADD CONSTRAINT fk_bookings_status
    FOREIGN KEY (status_id) REFERENCES booking_statuses (id) ON DELETE RESTRICT;

ALTER TABLE bookings
    ADD CONSTRAINT fk_bookings_employee
    FOREIGN KEY (employee_id) REFERENCES employees (id) ON DELETE SET NULL;

ALTER TABLE stays
    ADD CONSTRAINT fk_stays_client
    FOREIGN KEY (client_id) REFERENCES clients (id) ON DELETE RESTRICT;

ALTER TABLE stays
    ADD CONSTRAINT fk_stays_room
    FOREIGN KEY (room_id) REFERENCES rooms (id) ON DELETE RESTRICT;

ALTER TABLE stays
    ADD CONSTRAINT fk_stays_booking
    FOREIGN KEY (booking_id) REFERENCES bookings (id) ON DELETE SET NULL;

ALTER TABLE provided_services
    ADD CONSTRAINT fk_provided_services_stay
    FOREIGN KEY (stay_id) REFERENCES stays (id) ON DELETE CASCADE;

ALTER TABLE provided_services
    ADD CONSTRAINT fk_provided_services_service
    FOREIGN KEY (service_id) REFERENCES services (id) ON DELETE RESTRICT;

ALTER TABLE payments
    ADD CONSTRAINT fk_payments_stay
    FOREIGN KEY (stay_id) REFERENCES stays (id) ON DELETE RESTRICT;

ALTER TABLE payments
    ADD CONSTRAINT fk_payments_booking
    FOREIGN KEY (booking_id) REFERENCES bookings (id) ON DELETE CASCADE;

ALTER TABLE payments
    ADD CONSTRAINT fk_payments_payment_type
    FOREIGN KEY (payment_type_id) REFERENCES payment_types (id) ON DELETE RESTRICT;

ALTER TABLE reviews
    ADD CONSTRAINT fk_reviews_stay
    FOREIGN KEY (stay_id) REFERENCES stays (id) ON DELETE CASCADE;

ALTER TABLE reviews
    ADD CONSTRAINT fk_reviews_client
    FOREIGN KEY (client_id) REFERENCES clients (id) ON DELETE CASCADE;

ALTER TABLE client_bonuses
    ADD CONSTRAINT fk_client_bonuses_client
    FOREIGN KEY (client_id) REFERENCES clients (id) ON DELETE CASCADE;

ALTER TABLE client_bonuses
    ADD CONSTRAINT fk_client_bonuses_stay
    FOREIGN KEY (stay_id) REFERENCES stays (id) ON DELETE CASCADE;
