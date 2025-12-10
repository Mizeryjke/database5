DROP DATABASE IF EXISTS bookingdb;
CREATE DATABASE bookingdb CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE bookingdb;

-- =============================================
-- 1. СТВОРЕННЯ ТАБЛИЦЬ
-- =============================================

CREATE TABLE hotel_chains (
  chain_id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(150) NOT NULL,
  headquarters VARCHAR(255),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE locations (
  location_id INT AUTO_INCREMENT PRIMARY KEY,
  country VARCHAR(100) NOT NULL,
  region VARCHAR(100),
  city VARCHAR(100) NOT NULL,
  lat DECIMAL(9,6),
  lng DECIMAL(9,6)
) ENGINE=InnoDB;

CREATE TABLE hotels (
  hotel_id INT AUTO_INCREMENT PRIMARY KEY,
  chain_id INT NULL,
  name VARCHAR(200) NOT NULL,
  location_id INT NOT NULL,
  address VARCHAR(255),
  phone VARCHAR(50),
  email VARCHAR(100),
  stars TINYINT UNSIGNED,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_hotels_chain FOREIGN KEY (chain_id) REFERENCES hotel_chains(chain_id) ON DELETE SET NULL,
  CONSTRAINT fk_hotels_location FOREIGN KEY (location_id) REFERENCES locations(location_id) ON DELETE RESTRICT,
  UNIQUE KEY uk_hotel_email (email)
) ENGINE=InnoDB;

CREATE TABLE room_types (
  room_type_id INT AUTO_INCREMENT PRIMARY KEY,
  code VARCHAR(50) NOT NULL UNIQUE,
  description VARCHAR(255),
  capacity TINYINT UNSIGNED NOT NULL
) ENGINE=InnoDB;

CREATE TABLE rooms (
  room_id INT AUTO_INCREMENT PRIMARY KEY,
  hotel_id INT NOT NULL,
  room_type_id INT NOT NULL,
  room_number VARCHAR(20) NOT NULL,
  price DECIMAL(10,2) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_rooms_hotel FOREIGN KEY (hotel_id) REFERENCES hotels(hotel_id) ON DELETE CASCADE,
  CONSTRAINT fk_rooms_type FOREIGN KEY (room_type_id) REFERENCES room_types(room_type_id) ON DELETE RESTRICT,
  UNIQUE KEY uk_room_hotel_number (hotel_id, room_number)
) ENGINE=InnoDB;

CREATE TABLE amenities (
  amenity_id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) UNIQUE NOT NULL
) ENGINE=InnoDB;

CREATE TABLE hotel_amenities (
  hotel_id INT NOT NULL,
  amenity_id INT NOT NULL,
  PRIMARY KEY (hotel_id, amenity_id),
  CONSTRAINT fk_ha_hotel FOREIGN KEY (hotel_id) REFERENCES hotels(hotel_id) ON DELETE CASCADE,
  CONSTRAINT fk_ha_amenity FOREIGN KEY (amenity_id) REFERENCES amenities(amenity_id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE users (
  user_id INT AUTO_INCREMENT PRIMARY KEY,
  email VARCHAR(150) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  full_name VARCHAR(150),
  phone VARCHAR(50),
  registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  is_verified BOOLEAN DEFAULT FALSE,
  UNIQUE KEY uk_user_phone (phone)
) ENGINE=InnoDB;

-- Таблиця-журнал для логування видалень (ЗАВДАННЯ: тригер на видалення)
CREATE TABLE deleted_users_log (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    email VARCHAR(150),
    deleted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE reservations (
  reservation_id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  booking_code VARCHAR(50) NOT NULL UNIQUE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  status ENUM('pending','confirmed','checked_in','cancelled','completed') DEFAULT 'pending',
  total_amount DECIMAL(10,2) NOT NULL,
  FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE reserved_rooms (
  reserved_room_id INT AUTO_INCREMENT PRIMARY KEY,
  reservation_id INT NOT NULL,
  room_id INT NOT NULL,
  date_from DATE NOT NULL,
  date_to DATE NOT NULL,
  price_per_night DECIMAL(10,2) NOT NULL,
  CONSTRAINT fk_rr_reservation FOREIGN KEY (reservation_id) REFERENCES reservations(reservation_id) ON DELETE CASCADE,
  CONSTRAINT fk_rr_room FOREIGN KEY (room_id) REFERENCES rooms(room_id) ON DELETE RESTRICT
) ENGINE=InnoDB;

-- ЗАВДАННЯ: Додати додаткову довільну таблицю, зв'язок 1:M без FK, контроль тригерами
-- Таблиця: Журнал обслуговування кімнат
-- Поле maintenance_code має формат: 2 букви (окрім M,R) + '-' + 3 цифри + '-' + 2 цифри
CREATE TABLE room_maintenance (
    maintenance_id INT AUTO_INCREMENT PRIMARY KEY,
    room_id INT NOT NULL, -- Логічний зв'язок з rooms, але фізичного FK немає
    description TEXT,
    maintenance_code VARCHAR(20), 
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- =============================================
-- 2. ТРИГЕРИ
-- =============================================

DELIMITER //

-- 1. Тригер замість FK (Integrity constraint 1:M)
-- Перед вставкою в room_maintenance перевіряємо, чи існує room_id в rooms
CREATE TRIGGER trg_check_room_exists_insert
BEFORE INSERT ON room_maintenance
FOR EACH ROW
BEGIN
    DECLARE room_count INT;
    SELECT COUNT(*) INTO room_count FROM rooms WHERE room_id = NEW.room_id;
    IF room_count = 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Integrity Error: room_id does not exist in rooms table';
    END IF;
END //

-- 2. Тригер на перевірку формату (2 довільні букви окрім M і R + '-' + 3 цифри + '-' + 2 цифри)
-- Регулярний вираз: ^[^MRmr]{2}-[0-9]{3}-[0-9]{2}$
CREATE TRIGGER trg_check_maintenance_code_format
BEFORE INSERT ON room_maintenance
FOR EACH ROW
BEGIN
    IF NEW.maintenance_code NOT REGEXP '^[^MRmr]{2}-[0-9]{3}-[0-9]{2}$' THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Format Error: Code must be XX-000-00 (X != M,R)';
    END IF;
END //

-- 3. Тригер на логування видалення (Audit Log)
CREATE TRIGGER trg_log_user_delete
AFTER DELETE ON users
FOR EACH ROW
BEGIN
    INSERT INTO deleted_users_log (user_id, email) VALUES (OLD.user_id, OLD.email);
END //

-- 4. Тригер на заборону модифікації важливої таблиці (Payment/Transactions - симуляція)
-- Заборонимо змінювати created_at в таблиці reservations
CREATE TRIGGER trg_prevent_date_change
BEFORE UPDATE ON reservations
FOR EACH ROW
BEGIN
    IF NEW.created_at != OLD.created_at THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Security Warning: Cannot change creation date of reservation';
    END IF;
END //

DELIMITER ;

-- =============================================
-- 3. ЗБЕРЕЖЕНІ ПРОЦЕДУРИ ТА ФУНКЦІЇ
-- =============================================

DELIMITER //

-- 1. Параметризована вставка (ЗАВДАННЯ: вставка нових значень у довільну таблицю)
-- Викликається з user_controller
CREATE PROCEDURE sp_create_user(
    IN p_email VARCHAR(150),
    IN p_password_hash VARCHAR(255),
    IN p_full_name VARCHAR(150),
    IN p_phone VARCHAR(50),
    OUT p_new_id INT
)
BEGIN
    INSERT INTO users (email, password_hash, full_name, phone)
    VALUES (p_email, p_password_hash, p_full_name, p_phone);
    SET p_new_id = LAST_INSERT_ID();
END //

-- 2. Реалізація зв'язку М:М за текстовими значеннями (ЗАВДАННЯ)
-- Link Hotel and Amenity by Names
CREATE PROCEDURE sp_link_hotel_amenity_by_names(
    IN p_hotel_name VARCHAR(200),
    IN p_amenity_name VARCHAR(100)
)
BEGIN
    DECLARE v_hotel_id INT;
    DECLARE v_amenity_id INT;

    SELECT hotel_id INTO v_hotel_id FROM hotels WHERE name = p_hotel_name LIMIT 1;
    SELECT amenity_id INTO v_amenity_id FROM amenities WHERE name = p_amenity_name LIMIT 1;

    IF v_hotel_id IS NOT NULL AND v_amenity_id IS NOT NULL THEN
        -- Використовуємо INSERT IGNORE щоб уникнути помилок дублікатів
        INSERT IGNORE INTO hotel_amenities (hotel_id, amenity_id) VALUES (v_hotel_id, v_amenity_id);
    ELSE
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Hotel or Amenity not found by name';
    END IF;
END //

-- 3. Пакетна вставка 10 стрічок (ЗАВДАННЯ: Noname+No)
-- Вставляємо в amenities
CREATE PROCEDURE sp_insert_noname_amenities()
BEGIN
    DECLARE i INT DEFAULT 1;
    WHILE i <= 10 DO
        INSERT IGNORE INTO amenities (name) VALUES (CONCAT('Noname_Amenity_', i));
        SET i = i + 1;
    END WHILE;
END //

-- 4. Користувацька функція (Max ціна) (ЗАВДАННЯ: шукати Max, Min...)
CREATE FUNCTION fn_get_max_room_price_in_hotel(p_hotel_id INT) 
RETURNS DECIMAL(10,2)
DETERMINISTIC
READS SQL DATA
BEGIN
    DECLARE v_max_price DECIMAL(10,2);
    SELECT MAX(price) INTO v_max_price FROM rooms WHERE hotel_id = p_hotel_id;
    RETURN IFNULL(v_max_price, 0.00);
END //

-- Процедура, яка викликає цю функцію у SELECT
CREATE PROCEDURE sp_get_hotel_max_price(IN p_hotel_id INT)
BEGIN
    SELECT h.name, fn_get_max_room_price_in_hotel(p_hotel_id) as max_room_price
    FROM hotels h
    WHERE h.hotel_id = p_hotel_id;
END //

-- 5. Курсор з динамічним створенням таблиць (ЗАВДАННЯ: 2 таблиці зі штампом часу, копіювання)
CREATE PROCEDURE sp_cursor_dynamic_copy_rooms()
BEGIN
    DECLARE done INT DEFAULT FALSE;
    DECLARE v_room_id INT;
    DECLARE v_room_number VARCHAR(20);
    DECLARE v_price DECIMAL(10,2);
    DECLARE v_table_1 VARCHAR(64);
    DECLARE v_table_2 VARCHAR(64);
    DECLARE v_target_table VARCHAR(64);
    DECLARE v_sql_insert VARCHAR(1000);
    DECLARE v_timestamp VARCHAR(20);
    
    -- Курсор для читання з батьківської таблиці rooms
    DECLARE cur_rooms CURSOR FOR SELECT room_id, room_number, price FROM rooms;
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = TRUE;

    -- Генерація імен таблиць зі штампом часу
    SET v_timestamp = UNIX_TIMESTAMP();
    SET v_table_1 = CONCAT('rooms_backup_A_', v_timestamp);
    SET v_table_2 = CONCAT('rooms_backup_B_', v_timestamp);

    -- Динамічне створення таблиць (ідентична структура)
    SET @create_sql1 = CONCAT('CREATE TABLE ', v_table_1, ' LIKE rooms');
    PREPARE stmt1 FROM @create_sql1; 
    EXECUTE stmt1; 
    DEALLOCATE PREPARE stmt1;

    SET @create_sql2 = CONCAT('CREATE TABLE ', v_table_2, ' LIKE rooms');
    PREPARE stmt2 FROM @create_sql2; 
    EXECUTE stmt2; 
    DEALLOCATE PREPARE stmt2;

    OPEN cur_rooms;

    read_loop: LOOP
        FETCH cur_rooms INTO v_room_id, v_room_number, v_price;
        IF done THEN
            LEAVE read_loop;
        END IF;

        -- Випадковий вибір таблиці (50/50)
        IF RAND() < 0.5 THEN
            SET v_target_table = v_table_1;
        ELSE
            SET v_target_table = v_table_2;
        END IF;

        -- Формування INSERT запиту динамічно
        -- Увага: в реальному проекті треба обережно з SQL Injection, тут дані з нашої БД
        SET @ins_sql = CONCAT('INSERT INTO ', v_target_table, ' (room_id, room_number, price, hotel_id, room_type_id) SELECT room_id, room_number, price, hotel_id, room_type_id FROM rooms WHERE room_id = ', v_room_id);
        
        PREPARE stmt_ins FROM @ins_sql;
        EXECUTE stmt_ins;
        DEALLOCATE PREPARE stmt_ins;
        
    END LOOP;

    CLOSE cur_rooms;
    
    -- Повертаємо імена створених таблиць для бекенду
    SELECT v_table_1 as table_1, v_table_2 as table_2;
END //

DELIMITER ;

-- =============================================
-- 4. НАПОВНЕННЯ ДАНИМИ (Min 10 rows per table)
-- =============================================

INSERT INTO hotel_chains (name, headquarters) VALUES
('Sunrise Hotels','Madrid, Spain'),
('GlobalStay','London, UK'),
('ComfortLine','Kyiv, Ukraine'),
('AquaResorts','Miami, USA'),
('UrbanSleep','Berlin, Germany'),
('Hilton', 'McLean, USA'),
('Marriott', 'Bethesda, USA'),
('Accor', 'Paris, France'),
('Hyatt', 'Chicago, USA'),
('Radisson', 'Brussels, Belgium');

INSERT INTO locations (country, region, city, lat, lng) VALUES
('Spain','Madrid','Madrid',40.416, -3.703),
('UK','London','London',51.507, -0.127),
('Ukraine','Kyiv','Kyiv',50.450, 30.523),
('USA','Florida','Miami',25.761, -80.191),
('Germany','Berlin','Berlin',52.520, 13.405),
('Czech Republic','Prague','Prague',50.075, 14.437),
('France','Ile-de-France','Paris',48.856, 2.352),
('Italy','Lazio','Rome',41.902, 12.496),
('Poland','Mazovia','Warsaw',52.229, 21.012),
('Japan','Tokyo','Tokyo',35.676, 139.650);

INSERT INTO hotels (chain_id, name, location_id, address, stars, email) VALUES
(1,'Sunrise Gran Via',1,'Gran Via 1',4,'h1@test.com'),
(2,'GlobalStay London',2,'Baker St 10',5,'h2@test.com'),
(3,'ComfortLine Kyiv',3,'Khreshchatyk 1',3,'h3@test.com'),
(4,'AquaResorts Miami',4,'Ocean Dr 200',5,'h4@test.com'),
(5,'UrbanSleep Berlin',5,'Alexplatz 3',4,'h5@test.com'),
(6,'Hilton Prague',6,'V Celnici 7',5,'h6@test.com'),
(7,'Marriott Paris',7,'Champs Elysees',5,'h7@test.com'),
(8,'Accor Rome',8,'Via Roma 1',4,'h8@test.com'),
(9,'Hyatt Warsaw',9,'Center 1',5,'h9@test.com'),
(10,'Radisson Tokyo',10,'Shinjuku 1',4,'h10@test.com');

INSERT INTO room_types (code, description, capacity) VALUES
('STD','Standard',2), ('DLX','Deluxe',3), ('SUI','Suite',4), ('SGL','Single',1), ('FAM','Family',5),
('PRE','Premium',2), ('KIN','King',2), ('QUN','Queen',2), ('DBL','Double',2), ('TWN','Twin',2);

-- Вставка кімнат (забезпечуємо > 10 записів)
INSERT INTO rooms (hotel_id, room_type_id, room_number, price) VALUES
(1,1,'101',75.00), (1,2,'102',110.00), (1,4,'103',60.00),
(2,3,'201',350.00), (2,3,'202',360.00),
(3,1,'10A',45.00), (3,1,'10B',45.00), (3,4,'11A',35.00),
(4,3,'501',420.00), (4,5,'502',500.00),
(5,2,'305',140.00), (5,1,'306',95.00),
(6,2,'601',150.00), (6,1,'602',120.00),
(7,3,'701',400.00), (7,3,'702',410.00);

INSERT INTO amenities (name) VALUES
('WiFi'),('Pool'),('Breakfast'),('Parking'),('Spa'),
('Gym'),('Bar'),('AC'),('TV'),('Mini-bar');

INSERT INTO users (email, password_hash, full_name, phone, is_verified) VALUES
('u1@ex.com','hash1','User One','+1001',1),
('u2@ex.com','hash2','User Two','+1002',0),
('u3@ex.com','hash3','User Three','+1003',1),
('u4@ex.com','hash4','User Four','+1004',1),
('u5@ex.com','hash5','User Five','+1005',0),
('u6@ex.com','hash6','User Six','+1006',1),
('u7@ex.com','hash7','User Seven','+1007',1),
('u8@ex.com','hash8','User Eight','+1008',0),
('u9@ex.com','hash9','User Nine','+1009',1),
('u10@ex.com','hash10','User Ten','+1010',1);

INSERT INTO reservations (user_id, booking_code, total_amount, status) VALUES
(1,'BK1', 200, 'confirmed'),
(2,'BK2', 100, 'pending'),
(3,'BK3', 300, 'cancelled'),
(4,'BK4', 400, 'confirmed'),
(5,'BK5', 150, 'completed'),
(6,'BK6', 250, 'confirmed'),
(7,'BK7', 120, 'confirmed'),
(8,'BK8', 90, 'pending'),
(9,'BK9', 500, 'checked_in'),
(10,'BK10', 50, 'completed');

-- Тест тригера на цілісність
-- INSERT INTO room_maintenance (room_id, description, maintenance_code) VALUES (9999, 'Test', 'AB-123-45'); -- Помилка
-- INSERT INTO room_maintenance (room_id, description, maintenance_code) VALUES (1, 'Test', 'MM-123-45'); -- Помилка формату

INSERT INTO room_maintenance (room_id, description, maintenance_code) VALUES
(1, 'Broken lamp', 'AB-123-45'),
(2, 'Leaking tap', 'CD-456-78');