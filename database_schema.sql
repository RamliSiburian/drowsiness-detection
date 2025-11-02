-- ============================================
-- Drowsiness Detection System - Database Schema
-- ============================================

-- Create Database
CREATE DATABASE IF NOT EXISTS drowsiness_detection;
USE drowsiness_detection;

-- ============================================
-- Table: drivers
-- ============================================
CREATE TABLE IF NOT EXISTS drivers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    driver_name VARCHAR(100) NOT NULL,
    employee_id VARCHAR(50) UNIQUE NOT NULL,
    phone VARCHAR(20),
    email VARCHAR(100),
    photo_path VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    status ENUM('active', 'inactive') DEFAULT 'active',
    INDEX idx_employee_id (employee_id),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- Table: alerts
-- ============================================
CREATE TABLE IF NOT EXISTS alerts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    driver_id INT,
    driver_name VARCHAR(100),
    vehicle_number VARCHAR(50),
    status VARCHAR(50),
    confidence FLOAT,
    alert_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    location VARCHAR(255),
    FOREIGN KEY (driver_id) REFERENCES drivers(id) ON DELETE SET NULL,
    INDEX idx_driver_id (driver_id),
    INDEX idx_alert_time (alert_time),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- Table: detection_logs
-- ============================================
CREATE TABLE IF NOT EXISTS detection_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    driver_id INT,
    detection_type ENUM('drowsy', 'alert', 'yawning', 'eyes_closed') NOT NULL,
    confidence FLOAT,
    duration INT COMMENT 'Duration in seconds',
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (driver_id) REFERENCES drivers(id) ON DELETE CASCADE,
    INDEX idx_driver_id (driver_id),
    INDEX idx_timestamp (timestamp),
    INDEX idx_detection_type (detection_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- Sample Data (Optional - untuk testing)
-- ============================================

-- Insert sample drivers
INSERT INTO drivers (driver_name, employee_id, phone, email, status) VALUES
('Ahmad Rizki', 'EMP001', '+62812345678901', 'ahmad.rizki@company.com', 'active'),
('Budi Santoso', 'EMP002', '+62812345678902', 'budi.santoso@company.com', 'active'),
('Citra Dewi', 'EMP003', '+62812345678903', 'citra.dewi@company.com', 'active'),
('Doni Prasetyo', 'EMP004', '+62812345678904', 'doni.prasetyo@company.com', 'active'),
('Eko Wijaya', 'EMP005', '+62812345678905', 'eko.wijaya@company.com', 'inactive');

-- Insert sample alerts
INSERT INTO alerts (driver_id, driver_name, vehicle_number, status, confidence) VALUES
(1, 'Ahmad Rizki', 'B 1234 ABC', 'DROWSY', 0.95),
(1, 'Ahmad Rizki', 'B 1234 ABC', 'ALERT', 0.78),
(2, 'Budi Santoso', 'B 5678 DEF', 'YAWNING', 0.88),
(2, 'Budi Santoso', 'B 5678 DEF', 'DROWSY', 0.92),
(3, 'Citra Dewi', 'B 9012 GHI', 'ALERT', 0.85),
(3, 'Citra Dewi', 'B 9012 GHI', 'DROWSY', 0.97),
(4, 'Doni Prasetyo', 'B 3456 JKL', 'YAWNING', 0.82),
(4, 'Doni Prasetyo', 'B 3456 JKL', 'ALERT', 0.75);

-- Insert sample detection logs
INSERT INTO detection_logs (driver_id, detection_type, confidence, duration) VALUES
(1, 'drowsy', 0.95, 15),
(1, 'eyes_closed', 0.88, 8),
(2, 'yawning', 0.87, 5),
(2, 'drowsy', 0.92, 20),
(3, 'alert', 0.85, 0),
(4, 'yawning', 0.82, 7);

-- ============================================
-- Useful Queries
-- ============================================

-- Get all active drivers
-- SELECT * FROM drivers WHERE status = 'active' ORDER BY driver_name;

-- Get alerts for today
-- SELECT * FROM alerts WHERE DATE(alert_time) = CURDATE() ORDER BY alert_time DESC;

-- Get critical alerts (DROWSY) for today
-- SELECT * FROM alerts WHERE DATE(alert_time) = CURDATE() AND status = 'DROWSY';

-- Get driver with most alerts
-- SELECT driver_name, COUNT(*) as alert_count 
-- FROM alerts 
-- GROUP BY driver_id, driver_name 
-- ORDER BY alert_count DESC 
-- LIMIT 10;

-- Get alert statistics by status
-- SELECT status, COUNT(*) as count, AVG(confidence) as avg_confidence
-- FROM alerts
-- GROUP BY status;

-- Get alerts for specific date range
-- SELECT a.*, d.employee_id, d.phone 
-- FROM alerts a
-- LEFT JOIN drivers d ON a.driver_id = d.id
-- WHERE DATE(a.alert_time) BETWEEN '2025-01-01' AND '2025-12-31'
-- ORDER BY a.alert_time DESC;

-- Get driver performance summary
-- SELECT 
--     d.driver_name,
--     d.employee_id,
--     COUNT(a.id) as total_alerts,
--     SUM(CASE WHEN a.status = 'DROWSY' THEN 1 ELSE 0 END) as drowsy_count,
--     SUM(CASE WHEN a.status = 'YAWNING' THEN 1 ELSE 0 END) as yawning_count,
--     AVG(a.confidence) as avg_confidence
-- FROM drivers d
-- LEFT JOIN alerts a ON d.id = a.driver_id
-- GROUP BY d.id, d.driver_name, d.employee_id
-- ORDER BY total_alerts DESC;

-- Clean up old alerts (older than 90 days)
-- DELETE FROM alerts WHERE alert_time < DATE_SUB(NOW(), INTERVAL 90 DAY);

-- ============================================
-- Backup Commands
-- ============================================

-- Backup database:
-- mysqldump -u root -p drowsiness_detection > backup_drowsiness_$(date +%Y%m%d).sql

-- Restore database:
-- mysql -u root -p drowsiness_detection < backup_drowsiness_20250120.sql

-- ============================================
-- Maintenance
-- ============================================

-- Optimize tables
-- OPTIMIZE TABLE drivers, alerts, detection_logs;

-- Check table status
-- SHOW TABLE STATUS;

-- Check database size
-- SELECT 
--     table_schema AS 'Database',
--     ROUND(SUM(data_length + index_length) / 1024 / 1024, 2) AS 'Size (MB)'
-- FROM information_schema.tables
-- WHERE table_schema = 'drowsiness_detection'
-- GROUP BY table_schema;