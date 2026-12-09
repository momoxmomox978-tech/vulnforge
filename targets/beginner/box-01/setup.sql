CREATE DATABASE IF NOT EXISTS vulnforge_db;
USE vulnforge_db;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL,
    password VARCHAR(50) NOT NULL,
    flag VARCHAR(100) NOT NULL
);

INSERT INTO users (username, password, flag) VALUES 
('admin', 'supersecretpassword', 'VF{easy_b01_sqli_admin_9c4e}');