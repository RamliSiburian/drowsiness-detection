-- ============================================
-- Drowsiness Detection System - Complete Database
-- Version: 2.0 (with Camera Support)
-- Date: 2025-01-22
-- ============================================

-- Drop database if exists (HATI-HATI: Ini akan hapus semua data!)
-- Uncomment baris di bawah jika ingin fresh install
-- DROP DATABASE IF EXISTS drowsiness_detection;

-- Create Database
CREATE DATABASE IF NOT EXISTS drowsiness_detection;
USE drowsiness_detection;

-- ============================================
-- Table: drivers
-- ============================================
DROP TABLE IF EXISTS detection_logs;
DROP TABLE IF EXISTS alerts;
DROP TABLE IF EXISTS cameras;
DROP TABLE IF EXISTS drivers;

CREATE TABLE drivers (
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
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- Table: cameras
-- ============================================
CREATE TABLE cameras (
    id INT AUTO_INCREMENT PRIMARY KEY,
    camera_id VARCHAR(50) UNIQUE NOT NULL,
    camera_name VARCHAR(100) NOT NULL,
    ip_address VARCHAR(50),
    location VARCHAR(100),
    status ENUM('online', 'offline') DEFAULT 'offline',
    current_driver_id INT,
    last_heartbeat TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (current_driver_id) REFERENCES drivers(id) ON DELETE SET NULL,
    INDEX idx_camera_id (camera_id),
    INDEX idx_status (status),
    INDEX idx_last_heartbeat (last_heartbeat)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- Table: alerts
-- ============================================
CREATE TABLE alerts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    camera_id VARCHAR(50),
    driver_id INT,
    driver_name VARCHAR(100),
    vehicle_number VARCHAR(50),
    status VARCHAR(50),
    confidence FLOAT,
    alert_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    location VARCHAR(255),
    FOREIGN KEY (driver_id) REFERENCES drivers(id) ON DELETE SET NULL,
    INDEX idx_driver_id (driver_id),
    INDEX idx_camera_id (camera_id),
    INDEX idx_alert_time (alert_time),
    INDEX idx_status (status),
    INDEX idx_combined (camera_id, alert_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- Table: detection_logs
-- ============================================
CREATE TABLE detection_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    camera_id VARCHAR(50),
    driver_id INT,
    detection_type ENUM('drowsy', 'alert', 'yawning', 'eyes_closed') NOT NULL,
    confidence FLOAT,
    duration INT COMMENT 'Duration in seconds',
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (driver_id) REFERENCES drivers(id) ON DELETE CASCADE,
    INDEX idx_driver_id (driver_id),
    INDEX idx_camera_id (camera_id),
    INDEX idx_timestamp (timestamp),
    INDEX idx_detection_type (detection_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- Sample Data - Drivers
-- ============================================
INSERT INTO drivers (driver_name, employee_id, phone, email, status) VALUES
('Ahmad Rizki', 'EMP001', '+6281234567890', 'ahmad.rizki@company.com', 'active'),
('Budi Santoso', 'EMP002', '+6281234567891', 'budi.santoso@company.com', 'active'),
('Citra Dewi', 'EMP003', '+6281234567892', 'citra.dewi@company.com', 'active'),
('Doni Prasetyo', 'EMP004', '+6281234567893', 'doni.prasetyo@company.com', 'active'),
('Eko Wijaya', 'EMP005', '+6281234567894', 'eko.wijaya@company.com', 'inactive'),
('Fajar Ramadhan', 'EMP006', '+6281234567895', 'fajar.ramadhan@company.com', 'active'),
('Gita Permata', 'EMP007', '+6281234567896', 'gita.permata@company.com', 'active'),
('Hadi Kusuma', 'EMP008', '+6281234567897', 'hadi.kusuma@company.com', 'active');

-- ============================================
-- Sample Data - Cameras
-- ============================================
INSERT INTO cameras (camera_id, camera_name, ip_address, location, status) VALUES
('CAM001', 'Camera Depan', '192.168.1.101', 'Pintu Masuk', 'offline'),
('CAM002', 'Camera Belakang', '192.168.1.102', 'Area Parkir', 'offline'),
('CAM003', 'Camera Samping Kiri', '192.168.1.103', 'Samping Gedung A', 'offline'),
('CAM004', 'Camera Samping Kanan', '192.168.1.104', 'Samping Gedung B', 'offline'),
('CAM005', 'Camera Ruang Kontrol', '192.168.1.105', 'Ruang Monitoring', 'offline');

-- ============================================
-- Sample Data - Alerts (Optional)
-- ============================================
INSERT INTO alerts (camera_id, driver_id, driver_name, vehicle_number, status, confidence, alert_time) VALUES
('CAM001', 1, 'Ahmad Rizki', 'B 1234 ABC', 'ALERT', 0.85, NOW() - INTERVAL 1 HOUR),
('CAM001', 1, 'Ahmad Rizki', 'B 1234 ABC', 'DROWSY', 0.95, NOW() - INTERVAL 45 MINUTE),
('CAM002', 2, 'Budi Santoso', 'B 5678 DEF', 'YAWNING', 0.88, NOW() - INTERVAL 30 MINUTE),
('CAM002', 2, 'Budi Santoso', 'B 5678 DEF', 'ALERT', 0.78, NOW() - INTERVAL 25 MINUTE),
('CAM003', 3, 'Citra Dewi', 'B 9012 GHI', 'DROWSY', 0.92, NOW() - INTERVAL 20 MINUTE),
('CAM003', 3, 'Citra Dewi', 'B 9012 GHI', 'ALERT', 0.82, NOW() - INTERVAL 15 MINUTE),
('CAM001', 4, 'Doni Prasetyo', 'B 3456 JKL', 'YAWNING', 0.87, NOW() - INTERVAL 10 MINUTE),
('CAM004', 4, 'Doni Prasetyo', 'B 3456 JKL', 'DROWSY', 0.94, NOW() - INTERVAL 5 MINUTE),
('CAM005', 6, 'Fajar Ramadhan', 'B 7890 MNO', 'ALERT', 0.86, NOW() - INTERVAL 3 MINUTE),
('CAM002', 7, 'Gita Permata', 'B 2468 PQR', 'YAWNING', 0.89, NOW() - INTERVAL 1 MINUTE);

-- ============================================
-- Sample Data - Detection Logs (Optional)
-- ============================================
INSERT INTO detection_logs (camera_id, driver_id, detection_type, confidence, duration, timestamp) VALUES
('CAM001', 1, 'drowsy', 0.95, 15, NOW() - INTERVAL 45 MINUTE),
('CAM001', 1, 'eyes_closed', 0.88, 8, NOW() - INTERVAL 44 MINUTE),
('CAM002', 2, 'yawning', 0.87, 5, NOW() - INTERVAL 30 MINUTE),
('CAM002', 2, 'alert', 0.78, 0, NOW() - INTERVAL 25 MINUTE),
('CAM003', 3, 'drowsy', 0.92, 20, NOW() - INTERVAL 20 MINUTE),
('CAM003', 3, 'eyes_closed', 0.90, 12, NOW() - INTERVAL 19 MINUTE),
('CAM001', 4, 'yawning', 0.82, 7, NOW() - INTERVAL 10 MINUTE),
('CAM004', 4, 'drowsy', 0.94, 18, NOW() - INTERVAL 5 MINUTE);

-- ============================================
-- Useful Views
-- ============================================

-- View: Active Drivers with Latest Alert
CREATE OR REPLACE VIEW v_active_drivers AS
SELECT 
    d.*,
    COUNT(a.id) as total_alerts,
    MAX(a.alert_time) as last_alert_time,
    c.camera_id as assigned_camera,
    c.camera_name as assigned_camera_name
FROM drivers d
LEFT JOIN alerts a ON d.id = a.driver_id
LEFT JOIN cameras c ON d.id = c.current_driver_id
WHERE d.status = 'active'
GROUP BY d.id;

-- View: Camera Status Summary
CREATE OR REPLACE VIEW v_camera_status AS
SELECT 
    c.*,
    d.driver_name,
    d.employee_id,
    COUNT(a.id) as total_alerts_today,
    SUM(CASE WHEN a.status = 'DROWSY' THEN 1 ELSE 0 END) as drowsy_alerts_today
FROM cameras c
LEFT JOIN drivers d ON c.current_driver_id = d.id
LEFT JOIN alerts a ON c.camera_id = a.camera_id AND DATE(a.alert_time) = CURDATE()
GROUP BY c.id;

-- View: Daily Alert Summary
CREATE OR REPLACE VIEW v_daily_alerts AS
SELECT 
    DATE(alert_time) as alert_date,
    camera_id,
    driver_name,
    status,
    COUNT(*) as count,
    AVG(confidence) as avg_confidence
FROM alerts
GROUP BY DATE(alert_time), camera_id, driver_name, status
ORDER BY alert_date DESC;

-- ============================================
-- Stored Procedures
-- ============================================

DELIMITER //

-- Procedure: Clean old alerts (older than 90 days)
CREATE PROCEDURE sp_cleanup_old_alerts()
BEGIN
    DELETE FROM alerts WHERE alert_time < DATE_SUB(NOW(), INTERVAL 90 DAY);
    DELETE FROM detection_logs WHERE timestamp < DATE_SUB(NOW(), INTERVAL 90 DAY);
    SELECT CONCAT('Cleaned ', ROW_COUNT(), ' old records') as result;
END //

-- Procedure: Get driver statistics
CREATE PROCEDURE sp_driver_stats(IN p_driver_id INT)
BEGIN
    SELECT 
        d.driver_name,
        d.employee_id,
        COUNT(a.id) as total_alerts,
        SUM(CASE WHEN a.status = 'DROWSY' THEN 1 ELSE 0 END) as drowsy_count,
        SUM(CASE WHEN a.status = 'YAWNING' THEN 1 ELSE 0 END) as yawning_count,
        SUM(CASE WHEN a.status = 'ALERT' THEN 1 ELSE 0 END) as alert_count,
        AVG(a.confidence) as avg_confidence,
        MAX(a.alert_time) as last_alert,
        MIN(a.alert_time) as first_alert
    FROM drivers d
    LEFT JOIN alerts a ON d.id = a.driver_id
    WHERE d.id = p_driver_id
    GROUP BY d.id, d.driver_name, d.employee_id;
END //

-- Procedure: Mark cameras offline if no heartbeat
CREATE PROCEDURE sp_check_camera_status()
BEGIN
    UPDATE cameras 
    SET status = 'offline' 
    WHERE TIMESTAMPDIFF(SECOND, last_heartbeat, NOW()) > 30 
    AND status = 'online';
    
    SELECT CONCAT('Updated ', ROW_COUNT(), ' cameras to offline') as result;
END //

DELIMITER ;

-- ============================================
-- Useful Queries (commented)
-- ============================================

-- Get all active cameras with current driver
-- SELECT * FROM v_camera_status WHERE status = 'online';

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

-- Get alert statistics by camera
-- SELECT 
--     camera_id,
--     status,
--     COUNT(*) as count,
--     AVG(confidence) as avg_confidence
-- FROM alerts
-- WHERE DATE(alert_time) = CURDATE()
-- GROUP BY camera_id, status;

-- Get daily summary
-- SELECT * FROM v_daily_alerts WHERE alert_date = CURDATE();

-- Clean old alerts (call stored procedure)
-- CALL sp_cleanup_old_alerts();

-- Get driver stats
-- CALL sp_driver_stats(1);

-- Check camera status
-- CALL sp_check_camera_status();

-- ============================================
-- Verification
-- ============================================

-- Show all tables
SHOW TABLES;

-- Show table structures
DESCRIBE drivers;
DESCRIBE cameras;
DESCRIBE alerts;
DESCRIBE detection_logs;

-- Count records
SELECT 'Drivers' as Table_Name, COUNT(*) as Record_Count FROM drivers
UNION ALL
SELECT 'Cameras', COUNT(*) FROM cameras
UNION ALL
SELECT 'Alerts', COUNT(*) FROM alerts
UNION ALL
SELECT 'Detection Logs', COUNT(*) FROM detection_logs;

-- Show views
SHOW FULL TABLES WHERE TABLE_TYPE LIKE 'VIEW';

-- Show procedures
SHOW PROCEDURE STATUS WHERE Db = 'drowsiness_detection';

-- ============================================
-- Success Message
-- ============================================
SELECT '✅ Database drowsiness_detection berhasil dibuat!' as Status;
SELECT '📊 Total Tables: 4' as Info;
SELECT '👁️ Total Views: 3' as Info;
SELECT '⚙️ Total Stored Procedures: 3' as Info;
SELECT '🚀 Siap digunakan!' as Status;