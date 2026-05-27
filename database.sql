CREATE DATABASE IF NOT EXISTS smart_parking;
USE smart_parking;

DROP TABLE IF EXISTS user_operations;
DROP TABLE IF EXISTS bookings;
DROP TABLE IF EXISTS parking_locations;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    password VARCHAR(100) NOT NULL,
    vehicle_number VARCHAR(20),
    role ENUM('user','admin') NOT NULL DEFAULT 'user',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE parking_locations (
    id VARCHAR(10) PRIMARY KEY,
    name VARCHAR(160) NOT NULL,
    address VARCHAR(255) NOT NULL,
    city VARCHAR(60) NOT NULL,
    total_slots INT NOT NULL,
    price_per_hour INT NOT NULL,
    rating DECIMAL(2,1) NOT NULL,
    amenities VARCHAR(255) NOT NULL,
    lat DECIMAL(10,6),
    lng DECIMAL(10,6)
);

CREATE TABLE bookings (
    id VARCHAR(12) PRIMARY KEY,
    user_id INT NOT NULL,
    location_id VARCHAR(10) NOT NULL,
    slot_number INT NOT NULL,
    vehicle_number VARCHAR(20) NOT NULL,
    booking_date DATE NOT NULL,
    booking_time TIME NOT NULL,
    duration_hours INT NOT NULL,
    price_per_hour INT NOT NULL,
    total_price INT NOT NULL,
    status ENUM('active','cancelled') NOT NULL DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (location_id) REFERENCES parking_locations(id)
);

CREATE TABLE user_operations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    operation VARCHAR(80) NOT NULL,
    details TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

INSERT INTO users (name, phone, email, password, role) VALUES
('Administrator', '0000000000', 'admin', 'admin123', 'admin');

INSERT INTO parking_locations
(id, name, address, city, total_slots, price_per_hour, rating, amenities, lat, lng) VALUES
('h1', 'City Center Mall Parking', 'Near City Center, Mahatma Gandhi Road, Hubli', 'Hubli', 20, 30, 4.5, 'CCTV,Security,EV Charging,Lift', 15.3647, 75.1239),
('h2', 'Hubli Railway Station Parking', 'Railway Station Road, Hubli', 'Hubli', 20, 25, 4.2, 'CCTV,Security,Covered', 15.3522, 75.1389),
('h3', 'Hubli Bus Stand Parking', 'KSRTC Bus Stand, Hubli', 'Hubli', 20, 20, 4.0, 'CCTV,Security', 15.3489, 75.1298),
('h4', 'Market Road Parking', 'Market Road, Near Clock Tower, Hubli', 'Hubli', 20, 15, 3.8, 'Security,Open Parking', 15.3578, 75.1245),
('h5', 'KIMS Hospital Area Parking', 'Karnataka Institute of Medical Sciences, Hubli', 'Hubli', 20, 20, 4.3, 'CCTV,Security,Covered', 15.3712, 75.1156),
('h6', 'Unkal Lake Parking', 'Unkal Lake Road, Hubli', 'Hubli', 20, 18, 4.4, 'CCTV,Security,Open Parking', 15.3808, 75.1061),
('h7', 'INOX Cinemas Parking', 'INOX Cinemas, Gokul Road, Hubli', 'Hubli', 20, 35, 4.6, 'CCTV,Security,Cinema Parking,Covered', 15.3659, 75.1087),
('d1', 'Dharwad Bus Stand Parking', 'KSRTC Bus Stand, Dharwad', 'Dharwad', 20, 20, 4.1, 'CCTV,Security', 15.4587, 75.0078),
('d2', 'Karnataka University Parking', 'Karnataka University, Dharwad', 'Dharwad', 20, 15, 4.7, 'CCTV,Security,Large Area', 15.4678, 75.0234),
('d3', 'Market Square Parking', 'Market Square, Dharwad', 'Dharwad', 20, 25, 3.9, 'Security,Central Location', 15.4534, 75.0123),
('d4', 'Court Area Parking', 'District Court Complex, Dharwad', 'Dharwad', 20, 15, 4.0, 'CCTV,Security', 15.4612, 75.0198),
('d5', 'Old Dharwad Parking', 'Near Jagadguru Temple, Old Dharwad', 'Dharwad', 20, 10, 3.7, 'Security,Open Parking', 15.4456, 75.0089),
('d6', 'SDM College Parking', 'SDM College Road, Dharwad', 'Dharwad', 20, 18, 4.3, 'CCTV,Security,Student Area', 15.4582, 75.0211);
