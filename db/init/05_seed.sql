-- 05_seed.sql
-- Чистые тестовые данные для запуска приложения.
-- Без массовой генерации строк и без TRUNCATE в конце скрипта.

-- ============================================
-- 1. Справочники
-- ============================================

INSERT INTO hotels (name, address, rating, stars) VALUES
('Гранд Отель', 'г. Москва, ул. Тверская, д. 1', 4.8, 5),
('Уютный Дом', 'г. Санкт-Петербург, Невский пр., д. 10', 4.2, 3),
('Приморский', 'г. Сочи, ул. Морская, д. 5', 4.5, 4);

INSERT INTO booking_statuses (name) VALUES
('Ожидание приезда'),
('Реализована'),
('Отменена заказчиком'),
('Не приехал');

INSERT INTO clients (full_name, phone, passport, email, birth_date) VALUES
('Иванов Иван Иванович', '+7-900-123-45-67', '4510 123456', 'ivanov@mail.ru', '1985-03-15'),
('Иванова Мария Петровна', '+7-900-234-56-78', '4510 234567', 'ivanova@gmail.com', '1990-07-22'),
('Петрова Анна Сергеевна', '+7-900-345-67-89', '4511 345678', 'petrova@yandex.ru', '1992-11-05'),
('Сидоров Сидор Сидорович', '+7-900-456-78-90', '4512 456789', 'sidorov@gmail.com', '1978-01-30'),
('Смирнов Алексей Владимирович', '+7-900-567-89-01', '4513 567890', 'smirnov@mail.ru', '1995-09-12'),
('Кузнецова Елена Дмитриевна', '+7-900-678-90-12', '4514 678901', NULL, '1988-05-18');

INSERT INTO services (name, unit) VALUES
('Завтрак', 'шт'),
('Трансфер', 'км'),
('Спа-процедура', 'час'),
('Прачечная', 'кг'),
('Экскурсия', 'шт');

INSERT INTO payment_types (name, commision) VALUES
('Наличные', 0.00),
('Банковская карта', 2.50),
('Безналичный расчет', 1.00);

INSERT INTO positions (name) VALUES
('Администратор'),
('Горничная'),
('Менеджер'),
('Официант');

-- ============================================
-- 2. Типы номеров, тарифы и сотрудники
-- ============================================

INSERT INTO room_types (hotel_id, name, description) VALUES
((SELECT id FROM hotels WHERE name = 'Гранд Отель'), 'Люкс', 'Двухкомнатный номер с видом на Кремль'),
((SELECT id FROM hotels WHERE name = 'Гранд Отель'), 'Стандарт', 'Однокомнатный номер с одной кроватью'),
((SELECT id FROM hotels WHERE name = 'Гранд Отель'), 'Эконом', 'Небольшой номер без окна'),
((SELECT id FROM hotels WHERE name = 'Уютный Дом'), 'Эконом', 'Компактный номер с двумя кроватями'),
((SELECT id FROM hotels WHERE name = 'Уютный Дом'), 'Стандарт', 'Номер с видом на канал'),
((SELECT id FROM hotels WHERE name = 'Приморский'), 'Апартаменты', 'Трёхкомнатный номер с кухней'),
((SELECT id FROM hotels WHERE name = 'Приморский'), 'Люкс', 'Номер с панорамным видом на море');

INSERT INTO room_rates (room_type_id, start_date, end_date, price_per_night) VALUES
((SELECT id FROM room_types WHERE name = 'Люкс' AND hotel_id = (SELECT id FROM hotels WHERE name = 'Гранд Отель')), '2022-01-01', '2022-12-31', 15000.00),
((SELECT id FROM room_types WHERE name = 'Стандарт' AND hotel_id = (SELECT id FROM hotels WHERE name = 'Гранд Отель')), '2022-01-01', '2022-12-31', 9000.00),
((SELECT id FROM room_types WHERE name = 'Люкс' AND hotel_id = (SELECT id FROM hotels WHERE name = 'Гранд Отель')), CURRENT_DATE - 30, CURRENT_DATE + 365, 12000.00),
((SELECT id FROM room_types WHERE name = 'Стандарт' AND hotel_id = (SELECT id FROM hotels WHERE name = 'Гранд Отель')), CURRENT_DATE - 30, CURRENT_DATE + 365, 5000.00),
((SELECT id FROM room_types WHERE name = 'Эконом' AND hotel_id = (SELECT id FROM hotels WHERE name = 'Гранд Отель')), CURRENT_DATE - 30, CURRENT_DATE + 365, 2500.00),
((SELECT id FROM room_types WHERE name = 'Эконом' AND hotel_id = (SELECT id FROM hotels WHERE name = 'Уютный Дом')), CURRENT_DATE - 30, CURRENT_DATE + 365, 2200.00),
((SELECT id FROM room_types WHERE name = 'Стандарт' AND hotel_id = (SELECT id FROM hotels WHERE name = 'Уютный Дом')), CURRENT_DATE - 30, CURRENT_DATE + 365, 4500.00),
((SELECT id FROM room_types WHERE name = 'Апартаменты' AND hotel_id = (SELECT id FROM hotels WHERE name = 'Приморский')), CURRENT_DATE - 30, CURRENT_DATE + 365, 11000.00),
((SELECT id FROM room_types WHERE name = 'Люкс' AND hotel_id = (SELECT id FROM hotels WHERE name = 'Приморский')), CURRENT_DATE - 30, CURRENT_DATE + 365, 14000.00);

INSERT INTO service_rates (service_id, start_date, end_date, price) VALUES
((SELECT id FROM services WHERE name = 'Завтрак'), CURRENT_DATE - 30, CURRENT_DATE + 365, 500.00),
((SELECT id FROM services WHERE name = 'Трансфер'), CURRENT_DATE - 30, CURRENT_DATE + 365, 50.00),
((SELECT id FROM services WHERE name = 'Спа-процедура'), CURRENT_DATE - 30, CURRENT_DATE + 365, 2000.00),
((SELECT id FROM services WHERE name = 'Прачечная'), CURRENT_DATE - 30, CURRENT_DATE + 365, 300.00),
((SELECT id FROM services WHERE name = 'Экскурсия'), CURRENT_DATE - 30, CURRENT_DATE + 365, 1500.00);

INSERT INTO employees (position_id, full_name, phone, hire_date, hotel_id) VALUES
((SELECT id FROM positions WHERE name = 'Администратор'), 'Смирнова Ольга Петровна', '+7-911-111-11-11', '2020-01-15', (SELECT id FROM hotels WHERE name = 'Гранд Отель')),
((SELECT id FROM positions WHERE name = 'Горничная'), 'Кузнецова Мария Ивановна', '+7-911-222-22-22', '2021-02-01', (SELECT id FROM hotels WHERE name = 'Гранд Отель')),
((SELECT id FROM positions WHERE name = 'Менеджер'), 'Волков Дмитрий Александрович', '+7-911-333-33-33', '2019-11-10', (SELECT id FROM hotels WHERE name = 'Уютный Дом')),
((SELECT id FROM positions WHERE name = 'Администратор'), 'Иванов Пётр Сергеевич', '+7-911-444-44-44', '2022-03-20', (SELECT id FROM hotels WHERE name = 'Приморский')),
((SELECT id FROM positions WHERE name = 'Горничная'), 'Соколова Екатерина Андреевна', '+7-911-555-55-55', '2023-05-05', (SELECT id FROM hotels WHERE name = 'Уютный Дом')),
((SELECT id FROM positions WHERE name = 'Официант'), 'Морозов Артём Викторович', '+7-911-666-66-66', '2023-08-01', (SELECT id FROM hotels WHERE name = 'Гранд Отель'));

-- ============================================
-- 3. Номера и фотографии
-- ============================================

INSERT INTO rooms (room_type_id, room_number, floor, capacity, area) VALUES
((SELECT id FROM room_types WHERE name = 'Люкс' AND hotel_id = (SELECT id FROM hotels WHERE name = 'Гранд Отель')), '101', 1, 2, 45.5),
((SELECT id FROM room_types WHERE name = 'Стандарт' AND hotel_id = (SELECT id FROM hotels WHERE name = 'Гранд Отель')), '102', 1, 2, 25.0),
((SELECT id FROM room_types WHERE name = 'Стандарт' AND hotel_id = (SELECT id FROM hotels WHERE name = 'Гранд Отель')), '103', 1, 2, 26.5),
((SELECT id FROM room_types WHERE name = 'Эконом' AND hotel_id = (SELECT id FROM hotels WHERE name = 'Гранд Отель')), '104', 1, 1, 15.0),
((SELECT id FROM room_types WHERE name = 'Эконом' AND hotel_id = (SELECT id FROM hotels WHERE name = 'Уютный Дом')), '201', 2, 2, 18.0),
((SELECT id FROM room_types WHERE name = 'Стандарт' AND hotel_id = (SELECT id FROM hotels WHERE name = 'Уютный Дом')), '202', 2, 2, 24.0),
((SELECT id FROM room_types WHERE name = 'Апартаменты' AND hotel_id = (SELECT id FROM hotels WHERE name = 'Приморский')), '301', 3, 4, 80.0),
((SELECT id FROM room_types WHERE name = 'Люкс' AND hotel_id = (SELECT id FROM hotels WHERE name = 'Приморский')), '302', 3, 2, 50.0);

INSERT INTO room_photos (room_id, photo_url, upload_date, size) VALUES
((SELECT id FROM rooms WHERE room_number = '101'), 'https://example.com/101_1.jpg', CURRENT_DATE - 10, 1024000),
((SELECT id FROM rooms WHERE room_number = '101'), 'https://example.com/101_2.jpg', CURRENT_DATE - 10, 980000),
((SELECT id FROM rooms WHERE room_number = '102'), 'https://example.com/102_1.jpg', CURRENT_DATE - 5, 870000),
((SELECT id FROM rooms WHERE room_number = '301'), 'https://example.com/301_1.jpg', CURRENT_DATE - 3, 1200000);

-- ============================================
-- 4. Бронирования (с учётом автосоздания предоплат триггером)
-- ============================================

INSERT INTO bookings (client_id, room_type_id, status_id, employee_id, booking_date, check_in_date, check_out_date, guests_count, prepayment) VALUES
-- 1. Иванов: реализованная бронь (история)
((SELECT id FROM clients WHERE passport = '4510 123456'),
 (SELECT id FROM room_types WHERE name = 'Люкс' AND hotel_id = (SELECT id FROM hotels WHERE name = 'Гранд Отель')),
 (SELECT id FROM booking_statuses WHERE name = 'Реализована'),
 (SELECT id FROM employees WHERE full_name = 'Смирнова Ольга Петровна'),
 CURRENT_DATE - 60, CURRENT_DATE - 55, CURRENT_DATE - 50, 2, 5000.00),

-- 2. Иванова: реализованная бронь (история)
((SELECT id FROM clients WHERE passport = '4510 234567'),
 (SELECT id FROM room_types WHERE name = 'Стандарт' AND hotel_id = (SELECT id FROM hotels WHERE name = 'Гранд Отель')),
 (SELECT id FROM booking_statuses WHERE name = 'Реализована'),
 (SELECT id FROM employees WHERE full_name = 'Смирнова Ольга Петровна'),
 CURRENT_DATE - 40, CURRENT_DATE - 35, CURRENT_DATE - 30, 1, 3000.00),

-- 3. Петрова: ожидает приезда (будущая бронь)
((SELECT id FROM clients WHERE passport = '4511 345678'),
 (SELECT id FROM room_types WHERE name = 'Апартаменты' AND hotel_id = (SELECT id FROM hotels WHERE name = 'Приморский')),
 (SELECT id FROM booking_statuses WHERE name = 'Ожидание приезда'),
 (SELECT id FROM employees WHERE full_name = 'Иванов Пётр Сергеевич'),
 CURRENT_DATE - 5, CURRENT_DATE + 10, CURRENT_DATE + 15, 4, 8000.00),

-- 4. Сидоров: отменённая бронь
((SELECT id FROM clients WHERE passport = '4512 456789'),
 (SELECT id FROM room_types WHERE name = 'Эконом' AND hotel_id = (SELECT id FROM hotels WHERE name = 'Уютный Дом')),
 (SELECT id FROM booking_statuses WHERE name = 'Отменена заказчиком'),
 (SELECT id FROM employees WHERE full_name = 'Волков Дмитрий Александрович'),
 CURRENT_DATE - 20, CURRENT_DATE - 15, CURRENT_DATE - 10, 2, 0.00),

-- 5. Смирнов: реализованная бронь (история)
((SELECT id FROM clients WHERE passport = '4513 567890'),
 (SELECT id FROM room_types WHERE name = 'Люкс' AND hotel_id = (SELECT id FROM hotels WHERE name = 'Приморский')),
 (SELECT id FROM booking_statuses WHERE name = 'Реализована'),
 (SELECT id FROM employees WHERE full_name = 'Иванов Пётр Сергеевич'),
 CURRENT_DATE - 90, CURRENT_DATE - 85, CURRENT_DATE - 80, 2, 10000.00),

-- 6-8. Будущие активные брони
((SELECT id FROM clients WHERE passport = '4510 123456'),
 (SELECT id FROM room_types WHERE name = 'Люкс' AND hotel_id = (SELECT id FROM hotels WHERE name = 'Гранд Отель')),
 (SELECT id FROM booking_statuses WHERE name = 'Ожидание приезда'),
 (SELECT id FROM employees WHERE full_name = 'Смирнова Ольга Петровна'),
 CURRENT_DATE - 1, CURRENT_DATE + 5, CURRENT_DATE + 10, 2, 5000.00),

((SELECT id FROM clients WHERE passport = '4512 456789'),
 (SELECT id FROM room_types WHERE name = 'Эконом' AND hotel_id = (SELECT id FROM hotels WHERE name = 'Гранд Отель')),
 (SELECT id FROM booking_statuses WHERE name = 'Ожидание приезда'),
 (SELECT id FROM employees WHERE full_name = 'Смирнова Ольга Петровна'),
 CURRENT_DATE - 2, CURRENT_DATE + 3, CURRENT_DATE + 7, 1, 1500.00),

((SELECT id FROM clients WHERE passport = '4513 567890'),
 (SELECT id FROM room_types WHERE name = 'Стандарт' AND hotel_id = (SELECT id FROM hotels WHERE name = 'Гранд Отель')),
 (SELECT id FROM booking_statuses WHERE name = 'Ожидание приезда'),
 (SELECT id FROM employees WHERE full_name = 'Смирнова Ольга Петровна'),
 CURRENT_DATE, CURRENT_DATE + 14, CURRENT_DATE + 20, 3, 8000.00),

-- 9-10. Брони под актуальные проживания
((SELECT id FROM clients WHERE passport = '4510 123456'),
 (SELECT id FROM room_types WHERE name = 'Стандарт' AND hotel_id = (SELECT id FROM hotels WHERE name = 'Гранд Отель')),
 (SELECT id FROM booking_statuses WHERE name = 'Реализована'),
 (SELECT id FROM employees WHERE full_name = 'Смирнова Ольга Петровна'),
 CURRENT_DATE - 10, CURRENT_DATE - 2, CURRENT_DATE + 2, 2, 4000.00),

((SELECT id FROM clients WHERE passport = '4510 234567'),
 (SELECT id FROM room_types WHERE name = 'Эконом' AND hotel_id = (SELECT id FROM hotels WHERE name = 'Уютный Дом')),
 (SELECT id FROM booking_statuses WHERE name = 'Реализована'),
 (SELECT id FROM employees WHERE full_name = 'Волков Дмитрий Александрович'),
 CURRENT_DATE - 8, CURRENT_DATE - 1, CURRENT_DATE + 4, 2, 2000.00);

-- ============================================
-- 5. Проживания (завершённые и актуальные)
-- ============================================

INSERT INTO stays (client_id, room_id, booking_id, actual_check_in, actual_check_out, days_count, guests_count) VALUES
-- 1. Иванов в 101 (завершённое)
((SELECT id FROM clients WHERE passport = '4510 123456'),
 (SELECT id FROM rooms WHERE room_number = '101'),
 (SELECT id FROM bookings WHERE client_id = (SELECT id FROM clients WHERE passport = '4510 123456') AND check_in_date = CURRENT_DATE - 55),
 CURRENT_DATE - 55, CURRENT_DATE - 50, 5, 2),

-- 2. Иванова в 102 (завершённое)
((SELECT id FROM clients WHERE passport = '4510 234567'),
 (SELECT id FROM rooms WHERE room_number = '102'),
 (SELECT id FROM bookings WHERE client_id = (SELECT id FROM clients WHERE passport = '4510 234567') AND check_in_date = CURRENT_DATE - 35),
 CURRENT_DATE - 35, CURRENT_DATE - 30, 5, 1),

-- 3. Смирнов в 302 (завершённое)
((SELECT id FROM clients WHERE passport = '4513 567890'),
 (SELECT id FROM rooms WHERE room_number = '302'),
 (SELECT id FROM bookings WHERE client_id = (SELECT id FROM clients WHERE passport = '4513 567890') AND check_in_date = CURRENT_DATE - 85),
 CURRENT_DATE - 85, CURRENT_DATE - 80, 5, 2),

-- 4. Иванов в 103 (проживает прямо сейчас, выезд запланирован)
((SELECT id FROM clients WHERE passport = '4510 123456'),
 (SELECT id FROM rooms WHERE room_number = '103'),
 (SELECT id FROM bookings WHERE client_id = (SELECT id FROM clients WHERE passport = '4510 123456') AND check_in_date = CURRENT_DATE - 2),
 CURRENT_DATE - 2, CURRENT_DATE + 2, 4, 2),

-- 5. Иванова в 201 (проживает прямо сейчас, дата выезда ещё не зафиксирована)
((SELECT id FROM clients WHERE passport = '4510 234567'),
 (SELECT id FROM rooms WHERE room_number = '201'),
 (SELECT id FROM bookings WHERE client_id = (SELECT id FROM clients WHERE passport = '4510 234567') AND check_in_date = CURRENT_DATE - 1),
 CURRENT_DATE - 1, NULL, NULL, 2),

-- 6-8. Исторические проживания без брони
((SELECT id FROM clients WHERE passport = '4511 345678'),
 (SELECT id FROM rooms WHERE room_number = '103'),
 NULL, CURRENT_DATE - 100, CURRENT_DATE - 95, 5, 2),

((SELECT id FROM clients WHERE passport = '4512 456789'),
 (SELECT id FROM rooms WHERE room_number = '301'),
 NULL, CURRENT_DATE - 90, CURRENT_DATE - 85, 5, 2),

((SELECT id FROM clients WHERE passport = '4514 678901'),
 (SELECT id FROM rooms WHERE room_number = '301'),
 NULL, CURRENT_DATE - 70, CURRENT_DATE - 65, 5, 2),

-- 9-11. Дополнительные проживания Иванова (для демонстрации категории VIP)
((SELECT id FROM clients WHERE passport = '4510 123456'),
 (SELECT id FROM rooms WHERE room_number = '104'),
 NULL, CURRENT_DATE - 140, CURRENT_DATE - 135, 5, 1),

((SELECT id FROM clients WHERE passport = '4510 123456'),
 (SELECT id FROM rooms WHERE room_number = '102'),
 NULL, CURRENT_DATE - 160, CURRENT_DATE - 155, 5, 1),

((SELECT id FROM clients WHERE passport = '4510 123456'),
 (SELECT id FROM rooms WHERE room_number = '101'),
 NULL, CURRENT_DATE - 180, CURRENT_DATE - 175, 5, 1);

-- ============================================
-- 6. Оказанные услуги
-- ============================================

INSERT INTO provided_services (stay_id, service_id, quantity, date) VALUES
((SELECT id FROM stays WHERE room_id = (SELECT id FROM rooms WHERE room_number = '101') AND actual_check_in = CURRENT_DATE - 55),
 (SELECT id FROM services WHERE name = 'Завтрак'), 5, CURRENT_DATE - 54),
((SELECT id FROM stays WHERE room_id = (SELECT id FROM rooms WHERE room_number = '101') AND actual_check_in = CURRENT_DATE - 55),
 (SELECT id FROM services WHERE name = 'Трансфер'), 15, CURRENT_DATE - 55),

((SELECT id FROM stays WHERE room_id = (SELECT id FROM rooms WHERE room_number = '102') AND actual_check_in = CURRENT_DATE - 35),
 (SELECT id FROM services WHERE name = 'Спа-процедура'), 2, CURRENT_DATE - 34),
((SELECT id FROM stays WHERE room_id = (SELECT id FROM rooms WHERE room_number = '102') AND actual_check_in = CURRENT_DATE - 35),
 (SELECT id FROM services WHERE name = 'Прачечная'), 3, CURRENT_DATE - 33),

((SELECT id FROM stays WHERE room_id = (SELECT id FROM rooms WHERE room_number = '302')),
 (SELECT id FROM services WHERE name = 'Экскурсия'), 3, CURRENT_DATE - 84),
((SELECT id FROM stays WHERE room_id = (SELECT id FROM rooms WHERE room_number = '302')),
 (SELECT id FROM services WHERE name = 'Завтрак'), 5, CURRENT_DATE - 83),

((SELECT id FROM stays WHERE room_id = (SELECT id FROM rooms WHERE room_number = '103') AND actual_check_in = CURRENT_DATE - 2),
 (SELECT id FROM services WHERE name = 'Завтрак'), 2, CURRENT_DATE - 1),

((SELECT id FROM stays WHERE room_id = (SELECT id FROM rooms WHERE room_number = '201')),
 (SELECT id FROM services WHERE name = 'Трансфер'), 10, CURRENT_DATE - 1);

-- ============================================
-- 7. Платежи (дополнительно к автоматическим предоплатам по броням)
-- ============================================

INSERT INTO payments (stay_id, payment_type_id, amount, date) VALUES
((SELECT id FROM stays WHERE room_id = (SELECT id FROM rooms WHERE room_number = '101') AND actual_check_in = CURRENT_DATE - 55),
 (SELECT id FROM payment_types WHERE name = 'Банковская карта'), 58250.00, CURRENT_DATE - 50),
((SELECT id FROM stays WHERE room_id = (SELECT id FROM rooms WHERE room_number = '102') AND actual_check_in = CURRENT_DATE - 35),
 (SELECT id FROM payment_types WHERE name = 'Наличные'), 25000.00, CURRENT_DATE - 30),
((SELECT id FROM stays WHERE room_id = (SELECT id FROM rooms WHERE room_number = '302')),
 (SELECT id FROM payment_types WHERE name = 'Безналичный расчет'), 70000.00, CURRENT_DATE - 80),
((SELECT id FROM stays WHERE room_id = (SELECT id FROM rooms WHERE room_number = '103') AND actual_check_in = CURRENT_DATE - 2),
 (SELECT id FROM payment_types WHERE name = 'Банковская карта'), 20000.00, CURRENT_DATE - 2);

-- ============================================
-- 8. Отзывы (по одному на проживание; есть упоминания бассейна для GIN-поиска)
-- ============================================

INSERT INTO reviews (stay_id, client_id, rating, text, date) VALUES
((SELECT id FROM stays WHERE room_id = (SELECT id FROM rooms WHERE room_number = '101') AND actual_check_in = CURRENT_DATE - 55),
 (SELECT id FROM clients WHERE passport = '4510 123456'),
 5, 'Отличный отель, всё понравилось! Великолепный бассейн и свежие завтраки.', CURRENT_DATE - 49),

((SELECT id FROM stays WHERE room_id = (SELECT id FROM rooms WHERE room_number = '302')),
 (SELECT id FROM clients WHERE passport = '4513 567890'),
 4, 'Хороший отель, но дорогой ресторан. Бассейн понравился.', CURRENT_DATE - 79),

((SELECT id FROM stays WHERE room_id = (SELECT id FROM rooms WHERE room_number = '103') AND actual_check_in = CURRENT_DATE - 100),
 (SELECT id FROM clients WHERE passport = '4511 345678'),
 5, 'Великолепный сервис, всё супер!', CURRENT_DATE - 94),

((SELECT id FROM stays WHERE room_id = (SELECT id FROM rooms WHERE room_number = '301') AND actual_check_in = CURRENT_DATE - 90),
 (SELECT id FROM clients WHERE passport = '4512 456789'),
 5, 'Прекрасные апартаменты, чистый бассейн и вид на море.', CURRENT_DATE - 84),

((SELECT id FROM stays WHERE room_id = (SELECT id FROM rooms WHERE room_number = '301') AND actual_check_in = CURRENT_DATE - 70),
 (SELECT id FROM clients WHERE passport = '4514 678901'),
 4, 'Хороший отель, но есть недочеты.', CURRENT_DATE - 64);

-- Материализованное представление создаётся в 03_views.sql до заполнения таблиц,
-- поэтому после загрузки тестовых данных его необходимо обновить.
REFRESH MATERIALIZED VIEW mat_view_hotel_load;
