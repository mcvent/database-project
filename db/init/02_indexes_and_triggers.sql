-- 02_indexes_and_triggers.sql
-- Индексы, триггерные функции и триггеры базовых таблиц.
-- Триггеры INSTEAD OF для представлений создаются в 03_views.sql после самих представлений.

-- ============================================
-- 1. Индексы
-- ============================================

CREATE INDEX idx_clients_email_btree
    ON clients USING btree (email);

CREATE UNIQUE INDEX idx_clients_passport
    ON clients USING btree (passport);

CREATE INDEX idx_bookings_status_date
    ON bookings USING btree (status_id, check_in_date);

CREATE INDEX idx_stays_month_btree
    ON stays USING btree (extract(month FROM actual_check_in));

CREATE INDEX idx_payments_cover
    ON payments USING btree (date) INCLUDE (id, amount);

CREATE INDEX idx_bookings_partial_cover
    ON bookings USING btree (guests_count) INCLUDE (id, prepayment)
    WHERE status_id = 1;

CREATE INDEX idx_reviews_gin
    ON reviews USING gin (to_tsvector('russian', text));

CREATE INDEX idx_payments_booking_id
    ON payments USING btree (booking_id);

CREATE INDEX idx_payments_stay_id
    ON payments USING btree (stay_id);

-- ============================================
-- 2. Триггерные функции: INSERT
-- ============================================

CREATE OR REPLACE FUNCTION check_count_of_guests()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.guests_count >
        (SELECT capacity FROM rooms WHERE id = NEW.room_id) THEN
        RAISE EXCEPTION 'Количество гостей превышает вместимость номера!';
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION trg_instead_of_insert_booking()
RETURNS TRIGGER AS $$
DECLARE
    v_client_id INT;
BEGIN
    SELECT id INTO v_client_id FROM clients WHERE passport = NEW.client_passport;

    IF v_client_id IS NULL THEN
        RAISE EXCEPTION 'Клиент с паспортом % не найден', NEW.client_passport;
    END IF;

    INSERT INTO bookings (
        client_id,
        room_type_id,
        status_id,
        employee_id,
        booking_date,
        check_in_date,
        check_out_date,
        guests_count,
        prepayment
    ) VALUES (
        v_client_id,
        NEW.room_type_id,
        NEW.status_id,
        NEW.employee_id,
        CURRENT_DATE,
        NEW.check_in_date,
        NEW.check_out_date,
        NEW.guests_count,
        NEW.prepayment
    );

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION trg_after_insert_booking()
RETURNS TRIGGER AS $$
DECLARE
    v_payment_type_id INT;
BEGIN
    IF NEW.prepayment > 0 THEN
        SELECT id INTO v_payment_type_id FROM payment_types ORDER BY id LIMIT 1;

        INSERT INTO payments (
            stay_id,
            booking_id,
            payment_type_id,
            amount,
            date
        ) VALUES (
            NULL,
            NEW.id,
            v_payment_type_id,
            NEW.prepayment,
            CURRENT_DATE
        );
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION trg_before_insert_bookings_check_dates()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.check_in_date >= NEW.check_out_date THEN
        RAISE EXCEPTION 'Ошибка бронирования: дата заезда (%) должна быть раньше даты выезда (%)',
            NEW.check_in_date, NEW.check_out_date;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- ============================================
-- 3. Триггерные функции: UPDATE
-- ============================================

CREATE OR REPLACE FUNCTION trg_before_update_stays()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.actual_check_out IS NOT NULL AND NEW.actual_check_out <= NEW.actual_check_in THEN
        RAISE EXCEPTION 'Дата выезда (%) не может быть раньше или равна дате заезда (%)',
            NEW.actual_check_out, NEW.actual_check_in;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION trg_instead_of_update_bookings()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.client_id <> OLD.client_id THEN
        RAISE EXCEPTION 'Запрещено менять клиента в уже созданной брони';
    END IF;

    UPDATE bookings
    SET status_id = NEW.status_id,
        guests_count = NEW.guests_count
    WHERE id = OLD.id;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION trg_after_update_bookings()
RETURNS TRIGGER AS $$
DECLARE
    v_cancelled_status_id INT;
    v_payment_type_id INT;
BEGIN
    SELECT id INTO v_cancelled_status_id
    FROM booking_statuses
    WHERE name = 'Отменена заказчиком'
    LIMIT 1;

    IF NEW.status_id = v_cancelled_status_id AND OLD.status_id <> v_cancelled_status_id THEN
        IF OLD.prepayment > 0 THEN
            SELECT id INTO v_payment_type_id FROM payment_types ORDER BY id LIMIT 1;

            INSERT INTO payments (booking_id, stay_id, payment_type_id, amount, date)
            VALUES (NEW.id, NULL, v_payment_type_id, -OLD.prepayment, CURRENT_DATE);
        END IF;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION trg_before_update_services_check_date()
RETURNS TRIGGER AS $$
DECLARE
    v_check_in DATE;
    v_check_out DATE;
BEGIN
    SELECT actual_check_in, actual_check_out INTO v_check_in, v_check_out
    FROM stays WHERE id = NEW.stay_id;

    IF NEW.date < v_check_in OR (v_check_out IS NOT NULL AND NEW.date > v_check_out) THEN
        RAISE EXCEPTION 'Ошибка: дата оказания услуги (%) выходит за рамки проживания (% - %)',
            NEW.date, v_check_in, v_check_out;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- ============================================
-- 4. Триггерные функции: DELETE
-- ============================================

CREATE OR REPLACE FUNCTION trg_before_delete_clients()
RETURNS TRIGGER AS $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM stays
        WHERE client_id = OLD.id AND actual_check_out IS NULL
    ) THEN
        RAISE EXCEPTION 'Нельзя удалить клиента, так как он в настоящее время находится в отеле.';
    END IF;

    RETURN OLD;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION trg_instead_of_delete_bookings()
RETURNS TRIGGER AS $$
DECLARE
    v_cancelled_status_id INT;
BEGIN
    SELECT id INTO v_cancelled_status_id
    FROM booking_statuses
    WHERE name = 'Отменена заказчиком'
    LIMIT 1;

    UPDATE bookings
    SET status_id = v_cancelled_status_id
    WHERE id = OLD.id;

    RETURN OLD;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION trg_after_delete_stays()
RETURNS TRIGGER AS $$
BEGIN
    DELETE FROM provided_services WHERE stay_id = OLD.id;

    INSERT INTO deletion_log (table_name, record_id)
    VALUES ('stays', OLD.id);

    RETURN OLD;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION trg_before_delete_rooms()
RETURNS TRIGGER AS $$
BEGIN
    IF EXISTS (SELECT 1 FROM stays WHERE room_id = OLD.id) THEN
        RAISE EXCEPTION 'Ошибка: нельзя удалить номер (%), так как с ним связана история проживаний',
            OLD.room_number;
    END IF;
    RETURN OLD;
END;
$$ LANGUAGE plpgsql;

-- ============================================
-- 5. Триггеры базовых таблиц
-- ============================================

CREATE TRIGGER trg_before_insert_stays_check_guests
BEFORE INSERT ON stays
FOR EACH ROW
EXECUTE FUNCTION check_count_of_guests();

CREATE TRIGGER trg_before_insert_bookings_check_dates
BEFORE INSERT ON bookings
FOR EACH ROW
EXECUTE FUNCTION trg_before_insert_bookings_check_dates();

CREATE TRIGGER trg_after_insert_booking
AFTER INSERT ON bookings
FOR EACH ROW
EXECUTE FUNCTION trg_after_insert_booking();

CREATE TRIGGER trg_before_update_stays
BEFORE UPDATE ON stays
FOR EACH ROW
EXECUTE FUNCTION trg_before_update_stays();

CREATE TRIGGER trg_after_update_bookings
AFTER UPDATE ON bookings
FOR EACH ROW
EXECUTE FUNCTION trg_after_update_bookings();

CREATE TRIGGER trg_before_update_services_check_date
BEFORE UPDATE ON provided_services
FOR EACH ROW
EXECUTE FUNCTION trg_before_update_services_check_date();

CREATE TRIGGER trg_before_delete_clients
BEFORE DELETE ON clients
FOR EACH ROW
EXECUTE FUNCTION trg_before_delete_clients();

CREATE TRIGGER trg_after_delete_stays
AFTER DELETE ON stays
FOR EACH ROW
EXECUTE FUNCTION trg_after_delete_stays();

CREATE TRIGGER trg_before_delete_rooms
BEFORE DELETE ON rooms
FOR EACH ROW
EXECUTE FUNCTION trg_before_delete_rooms();
