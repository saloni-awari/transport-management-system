CREATE DATABASE transport_db;
USE transport_db;

CREATE TABLE admin (
  id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(50),
  password_hash VARCHAR(255)
);

CREATE TABLE vehicle (
  id INT AUTO_INCREMENT PRIMARY KEY,
  registration_no VARCHAR(50),
  model VARCHAR(100),
  capacity INT,
  status VARCHAR(50)
);

CREATE TABLE driver (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100),
  phone VARCHAR(20),
  license_no VARCHAR(50)
);

CREATE TABLE route (
  id INT AUTO_INCREMENT PRIMARY KEY,
  origin VARCHAR(100),
  destination VARCHAR(100),
  distance_km DECIMAL(6,2)
);

CREATE TABLE booking (
  id INT AUTO_INCREMENT PRIMARY KEY,
  customer_name VARCHAR(100),
  customer_phone VARCHAR(20),
  vehicle_id INT,
  driver_id INT,
  route_id INT,
  trip_date DATE,
  status VARCHAR(50),
  fare DECIMAL(10,2)
);
