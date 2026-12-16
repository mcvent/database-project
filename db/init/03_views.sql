-- 03_views.sql
-- Все представления БД «Гостиничная система» (тема 5 и тема 6).
-- Представление view_active_bookings приведено к финальной версии из темы 6,
-- чтобы поддерживать ввод и изменение данных через INSTEAD OF-триггеры.

-- ============================================
-- 1. Простые представления для отчётов
-- ============================================

CREATE OR REPLACE VIEW view_actual_services_prices AS
SELECT
    s.name AS service_name,
    s.unit AS unit_of_measure,
    sr.price AS current_price
FROM services s
JOIN service_rates sr ON s.id = sr.service_id
WHERE CURRENT_DATE BETWEEN sr.start_date AND sr.end_date;

CREATE OR REPLACE VIEW view_current_guests AS
SELECT
    h.name AS hotel_name,
    r.room_number,
    c.full_name AS client_name,
    c.phone AS client_phone,
    s.actual_check_in,
    s.actual_check_out
FROM stays s
JOIN clients c ON s.client_id = c.id
JOIN rooms r ON s.room_id = r.id
JOIN room_types rt ON r.room_type_id = rt.id
JOIN hotels h ON rt.hotel_id = h.id
WHERE CURRENT_DATE BETWEEN s.actual_check_in AND COALESCE(s.actual_check_out, CURRENT_DATE);

-- ============================================
-- 2. Обновляемые представления (тема 5)
-- ============================================

CREATE OR REPLACE VIEW view_base_active_bookings AS
SELECT
    id,
    client_id,
    room_type_id,
    status_id,
    employee_id,
    guests_count,
    prepayment,
    check_in_date,
    check_out_date
FROM bookings
WHERE status_id = 1;

CREATE OR REPLACE VIEW view_local_2_guests AS
SELECT *
FROM view_base_active_bookings
WHERE guests_count = 2
WITH CASCADED CHECK OPTION;

-- ============================================
-- 3. Обновляемые представления с триггерами (тема 6)
-- ============================================

CREATE OR REPLACE VIEW view_active_bookings AS
SELECT
    id,
    client_id,
    status_id,
    guests_count,
    prepayment
FROM bookings
WHERE status_id IN (
    SELECT id FROM booking_statuses WHERE name = 'Ожидание приезда'
);

CREATE OR REPLACE VIEW view_new_booking AS
SELECT
    b.id AS booking_id,
    c.passport AS client_passport,
    b.room_type_id,
    b.status_id,
    b.employee_id,
    b.check_in_date,
    b.check_out_date,
    b.guests_count,
    b.prepayment
FROM bookings b
JOIN clients c ON b.client_id = c.id;

CREATE TRIGGER trg_instead_of_insert_booking
INSTEAD OF INSERT ON view_new_booking
FOR EACH ROW
EXECUTE FUNCTION trg_instead_of_insert_booking();

CREATE TRIGGER trg_instead_of_update_bookings
INSTEAD OF UPDATE ON view_active_bookings
FOR EACH ROW
EXECUTE FUNCTION trg_instead_of_update_bookings();

CREATE TRIGGER trg_instead_of_delete_bookings
INSTEAD OF DELETE ON view_active_bookings
FOR EACH ROW
EXECUTE FUNCTION trg_instead_of_delete_bookings();

-- ============================================
-- 4. Материализованное индексированное представление
-- ============================================

CREATE MATERIALIZED VIEW mat_view_hotel_load AS
SELECT
    h.name AS hotel_name,
    rt.name AS room_type_name,
    COUNT(s.id) AS total_stays,
    ROUND(AVG(s.days_count), 2) AS avg_days,
    SUM(s.days_count) AS total_days
FROM hotels h
JOIN room_types rt ON h.id = rt.hotel_id
JOIN rooms r ON rt.id = r.room_type_id
JOIN stays s ON r.id = s.room_id
GROUP BY h.name, rt.name;

CREATE INDEX idx_mat_hotel_load_name
    ON mat_view_hotel_load (hotel_name);
