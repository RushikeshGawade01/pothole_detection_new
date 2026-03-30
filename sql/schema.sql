CREATE DATABASE IF NOT EXISTS pothole_db;
USE pothole_db;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS contractors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    phone VARCHAR(20),
    latitude DOUBLE NOT NULL,
    longitude DOUBLE NOT NULL,
    active BOOLEAN DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS potholes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    image_path VARCHAR(255) NOT NULL,
    output_image_path VARCHAR(255),
    latitude DOUBLE NOT NULL,
    longitude DOUBLE NOT NULL,
    is_pothole BOOLEAN DEFAULT FALSE,
    confidence DOUBLE,
    severity VARCHAR(20),
    status VARCHAR(20) DEFAULT 'NEW',
    assigned_contractor_id INT,
    CONSTRAINT fk_potholes_user FOREIGN KEY (user_id) REFERENCES users(id),
    CONSTRAINT fk_potholes_contractor FOREIGN KEY (assigned_contractor_id) REFERENCES contractors(id)
);

INSERT INTO users (name, email) VALUES
('Alice', 'alice@example.com'),
('Bob', 'bob@example.com');
