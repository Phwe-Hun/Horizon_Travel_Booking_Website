/* StudentName=Nang Phwe Hleng Hun */
/* StudentID=24043841 */



USE horizon_travel;

DROP TABLE IF EXISTS bookings;

CREATE TABLE bookings (
    booking_id INT AUTO_INCREMENT PRIMARY KEY,
    journey_id INT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL,
    from_city VARCHAR(100),
    to_city VARCHAR(100),
    departure_time VARCHAR(20),
    arrival_time VARCHAR(20),
    fare VARCHAR(20),
    payment_method VARCHAR(50),
    booking_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (journey_id) REFERENCES flights(journey_id) ON DELETE CASCADE
);

CREATE TABLE admins (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(100) NOT NULL,
    password VARCHAR(100) NOT NULL
);
INSERT INTO admins (email, password) VALUES ('admin@gmail.com', '<hashed_password>');
SELECT email, password FROM admins WHERE email = 'admin@gmail.com';

SELECT * FROM horizon_travel.flights;
DELETE FROM flights;
DROP TABLE flights;

CREATE TABLE flights (
    flight_id INT AUTO_INCREMENT PRIMARY KEY,
    origin VARCHAR(100),
    destination VARCHAR(100),
    departure_time TIME,
    arrival_time TIME,
    price DECIMAL(10,2),
    airline VARCHAR(100)
);
INSERT INTO flights (origin, destination, departure_time, arrival_time, price, airline) VALUES
('Newcastle', 'Bristol', '17:45', '19:00', 90.00, 'SkyFly'),
('Bristol', 'Newcastle', '09:00', '10:15', 90.00, 'SkyFly'),
('Cardiff', 'Edinburgh', '07:00', '08:30', 90.00, 'SkyFly'),
('Bristol', 'Manchester', '12:30', '13:30', 80.00, 'SkyFly'),
('Manchester', 'Bristol', '13:20', '14:20', 80.00, 'SkyFly'),
('Bristol', 'London', '13:00', '14:15', 80.00, 'SkyFly'),
('London', 'Manchester', '13:00', '14:00', 100.00, 'SkyFly'),
('Manchester', 'Glasgow', '12:20', '13:30', 100.00, 'SkyFly'),
('Bristol', 'Glasgow', '08:40', '09:45', 110.00, 'SkyFly'),
('Glasgow', 'Newcastle', '14:30', '15:45', 100.00, 'SkyFly'),
('Newcastle', 'Manchester', '16:15', '17:05', 100.00, 'SkyFly'),
('Manchester', 'Bristol', '18:25', '19:30', 80.00, 'SkyFly'),
('Bristol', 'Manchester', '06:20', '07:20', 80.00, 'SkyFly'),
('Portsmouth', 'Dundee', '12:00', '14:00', 120.00, 'SkyFly'),
('Dundee', 'Portsmouth', '10:00', '12:00', 120.00, 'SkyFly'),
('Edinburgh', 'Cardiff', '18:30', '20:00', 90.00, 'SkyFly'),
('Southampton', 'Manchester', '12:00', '13:30', 90.00, 'SkyFly'),
('Manchester', 'Southampton', '19:00', '20:30', 90.00, 'SkyFly'),
('Birmingham', 'Newcastle', '17:00', '17:45', 100.00, 'SkyFly'),
('Newcastle', 'Birmingham', '07:00', '07:45', 100.00, 'SkyFly'),
('Aberdeen', 'Portsmouth', '08:00', '09:30', 100.00, 'SkyFly');

SELECT * FROM flights;

DELETE FROM flights
WHERE id > 21;
DELETE f1 FROM flights f1
INNER JOIN flights f2 
WHERE f1.id < f2.id
AND f1.source = f2.source
AND f1.destination = f2.destination
AND f1.departure_time = f2.departure_time
AND f1.arrival_time = f2.arrival_time
AND f1.price = f2.price;
SELECT COUNT(*) FROM flights;

SHOW TRIGGERS LIKE 'flights';
SHOW TABLES;

ALTER TABLE flights AUTO_INCREMENT = 1;
SELECT * FROM flights;
DESCRIBE flights;

SELECT * FROM flights WHERE id <= 21;
ALTER TABLE flights CHANGE flight_id journey_id INT;

SELECT journey_id, from_city, to_city FROM flights;

contact_messages

USE horizon_travel;
CREATE TABLE signup (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL
);
INSERT INTO admins (email, password)
VALUES ('admin@gmail.com', '$2b$12$upkM8yYM85IOvD2mBj0IF.x5lO5kSlKNF22.eq0RJehzWBAcrc0WS');

CREATE TABLE messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) DEFAULT NULL,
    email VARCHAR(100) DEFAULT NULL,
    message TEXT DEFAULT NULL,
    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
