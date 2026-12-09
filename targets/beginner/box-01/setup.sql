CREATE DATABASE IF NOT EXISTS vulnforge_db;
USE vulnforge_db;

DROP TABLE IF EXISTS users;

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL,
    password VARCHAR(50) NOT NULL,
    flag VARCHAR(100) NOT NULL
);

INSERT INTO users (username, password, flag) VALUES 
('admin', 'supersecretpassword', 'VF{easy_b01_sqli_admin_9c4e}');

CREATE USER IF NOT EXISTS 'vulnforge_app'@'127.0.0.1' IDENTIFIED BY 'vulnforge_app_password';
GRANT SELECT ON vulnforge_db.users TO 'vulnforge_app'@'127.0.0.1';
FLUSH PRIVILEGES;