-- 04_procedures.sql
-- Хранимые функции темы 7: экранные отчёты и расчёты предметной области.

-- Составной тип для возврата списка свободных номеров
CREATE TYPE room_info AS (
    room_id INT,
    room_number VARCHAR,
    room_type_name VARCHAR,
    capacity INT,
    price_per_night NUMERIC
);

-- ============================================
-- 1. Расчёт полной стоимости проживания и услуг
-- ============================================

CREATE OR REPLACE FUNCTION get_stay_total_cost(p_stay_id INT)
RETURNS NUMERIC AS $$
    SELECT
        COALESCE((
            SELECT s.days_count * rr.price_per_night
            FROM stays s
            JOIN rooms r ON s.room_id = r.id
            JOIN room_types rt ON r.room_type_id = rt.id
            JOIN room_rates rr ON rt.id = rr.room_type_id
            WHERE s.id = p_stay_id
              AND CURRENT_DATE BETWEEN rr.start_date AND rr.end_date
        ), 0)
        +
        COALESCE((
            SELECT SUM(ps.quantity * sr.price)
            FROM provided_services ps
            JOIN service_rates sr ON ps.service_id = sr.service_id
            WHERE ps.stay_id = p_stay_id
              AND CURRENT_DATE BETWEEN sr.start_date AND sr.end_date
        ), 0);
$$ LANGUAGE SQL STABLE;

-- ============================================
-- 2. Категория лояльности клиента по числу проживаний
-- ============================================

CREATE OR REPLACE FUNCTION get_client_category(
    p_client_id INT,
    p_vip_threshold INT DEFAULT 5,
    p_gold_threshold INT DEFAULT 3
)
RETURNS TEXT AS $$
DECLARE
    v_stay_count INT;
BEGIN
    SELECT COUNT(*) INTO v_stay_count
    FROM stays
    WHERE client_id = p_client_id
      AND actual_check_out IS NOT NULL;

    IF v_stay_count >= p_vip_threshold THEN
        RETURN 'VIP';
    ELSIF v_stay_count >= p_gold_threshold THEN
        RETURN 'Gold';
    ELSE
        RETURN 'Standard';
    END IF;
END;
$$ LANGUAGE plpgsql STABLE;

-- ============================================
-- 3. Список свободных номеров отеля на выбранные даты
-- ============================================

CREATE OR REPLACE FUNCTION get_available_rooms(
    p_hotel_id INT,
    p_check_in DATE,
    p_check_out DATE
)
RETURNS SETOF room_info AS $$
BEGIN
    RETURN QUERY
    SELECT
        r.id,
        r.room_number,
        rt.name,
        r.capacity,
        rr.price_per_night
    FROM rooms r
    JOIN room_types rt ON r.room_type_id = rt.id
    JOIN room_rates rr ON rt.id = rr.room_type_id
    WHERE rt.hotel_id = p_hotel_id
      AND CURRENT_DATE BETWEEN rr.start_date AND rr.end_date
      AND NOT EXISTS (
          SELECT 1 FROM stays s
          WHERE s.room_id = r.id
            AND daterange(s.actual_check_in, COALESCE(s.actual_check_out, 'infinity'::date), '[]')
                && daterange(p_check_in, p_check_out, '[]')
      );
END;
$$ LANGUAGE plpgsql STABLE;

-- ============================================
-- 4. Детализация счёта по оказанным услугам проживания
-- ============================================

CREATE OR REPLACE FUNCTION get_stay_invoice(p_stay_id INT)
RETURNS TABLE (
    service_name VARCHAR,
    quantity INT,
    price NUMERIC,
    total NUMERIC
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        s.name,
        ps.quantity,
        sr.price,
        ps.quantity * sr.price AS total
    FROM provided_services ps
    JOIN services s ON ps.service_id = s.id
    JOIN service_rates sr ON s.id = sr.service_id
    WHERE ps.stay_id = p_stay_id
      AND CURRENT_DATE BETWEEN sr.start_date AND sr.end_date;
END;
$$ LANGUAGE plpgsql STABLE;

-- ============================================
-- 5. Массовое начисление бонусных баллов за завершённые проживания
-- ============================================

CREATE OR REPLACE FUNCTION accrue_bonus_points(p_percent NUMERIC)
RETURNS INT AS $$
DECLARE
    v_stay RECORD;
    v_total_points INT := 0;
    v_points INT;
BEGIN
    FOR v_stay IN
        SELECT s.id, s.client_id, s.days_count * rr.price_per_night AS cost
        FROM stays s
        JOIN rooms r ON s.room_id = r.id
        JOIN room_types rt ON r.room_type_id = rt.id
        JOIN room_rates rr ON rt.id = rr.room_type_id
        WHERE s.actual_check_out IS NOT NULL
          AND CURRENT_DATE BETWEEN rr.start_date AND rr.end_date
    LOOP
        v_points := ROUND(v_stay.cost * p_percent / 100);

        INSERT INTO client_bonuses (client_id, stay_id, points)
        VALUES (v_stay.client_id, v_stay.id, v_points);

        v_total_points := v_total_points + v_points;
    END LOOP;

    RETURN v_total_points;
END;
$$ LANGUAGE plpgsql;
