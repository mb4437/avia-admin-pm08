-- Создание таблиц и начального администратора для avia_booking
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    login VARCHAR(50) NOT NULL UNIQUE,
    full_name VARCHAR(150),
    email VARCHAR(150) UNIQUE,
    role_id INT DEFAULT 2,
    is_active TINYINT(1) DEFAULT 1,
    password_hash VARCHAR(255) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS airlines (
    id INT AUTO_INCREMENT PRIMARY KEY,
    iata_code VARCHAR(2) NOT NULL UNIQUE,
    name VARCHAR(120) NOT NULL,
    country VARCHAR(80) NOT NULL,
    is_active TINYINT(1) DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS flights (
    id INT AUTO_INCREMENT PRIMARY KEY,
    flight_number VARCHAR(16) NOT NULL,
    airline_id INT NOT NULL,
    origin_iata VARCHAR(3) NOT NULL,
    dest_iata VARCHAR(3) NOT NULL,
    departure_at DATETIME NOT NULL,
    arrival_at DATETIME NOT NULL,
    total_seats INT NOT NULL DEFAULT 160,
    status VARCHAR(20) NOT NULL DEFAULT 'scheduled',
    INDEX idx_flight_number (flight_number),
    CONSTRAINT fk_flights_airline FOREIGN KEY (airline_id) REFERENCES airlines(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS tariffs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    flight_id INT NOT NULL,
    cabin_class VARCHAR(20) NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    baggage_kg INT DEFAULT 23,
    is_refundable TINYINT(1) DEFAULT 0,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_tariffs_flight FOREIGN KEY (flight_id) REFERENCES flights(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS bookings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    booking_code VARCHAR(10) NOT NULL UNIQUE,
    flight_id INT NOT NULL,
    tariff_id INT NOT NULL,
    passenger_name VARCHAR(150) NOT NULL,
    total_amount DECIMAL(10,2) NOT NULL,
    status VARCHAR(20) DEFAULT 'confirmed',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_bookings_flight FOREIGN KEY (flight_id) REFERENCES flights(id),
    CONSTRAINT fk_bookings_tariff FOREIGN KEY (tariff_id) REFERENCES tariffs(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS audit_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    admin_id INT NOT NULL,
    action VARCHAR(20) NOT NULL,
    entity_type VARCHAR(50) NOT NULL,
    entity_id INT,
    details TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_audit_admin FOREIGN KEY (admin_id) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Начальный администратор (рекомендуется заменить пароль на PBKDF2-хэш Werkzeug)
INSERT INTO users (login, full_name, email, role_id, is_active, password_hash)
VALUES ('admin', 'Администратор', 'admin@avia-admin.local', 1, 1, 'Admin123!')
ON DUPLICATE KEY UPDATE
    role_id = VALUES(role_id),
    is_active = VALUES(is_active),
    password_hash = VALUES(password_hash);
