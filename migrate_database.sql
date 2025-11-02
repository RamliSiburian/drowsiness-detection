-- ============================================
-- Migration Script: Add Camera Support
-- Jalankan script ini untuk update database existing
-- ============================================

USE drowsiness_detection;

-- 1. Create cameras table
CREATE TABLE IF NOT EXISTS cameras (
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
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. Add camera_id column to alerts table
ALTER TABLE alerts 
ADD COLUMN camera_id VARCHAR(50) AFTER id;

-- 3. Add index for camera_id in alerts
ALTER TABLE alerts 
ADD INDEX idx_camera_id (camera_id);

-- 4. Add camera_id column to detection_logs table
ALTER TABLE detection_logs 
ADD COLUMN camera_id VARCHAR(50) AFTER id;

-- 5. Add index for camera_id in detection_logs
ALTER TABLE detection_logs 
ADD INDEX idx_camera_id (camera_id);

-- 6. Insert sample cameras (optional)
INSERT INTO cameras (camera_id, camera_name, ip_address, location, status) VALUES
('CAM001', 'Camera Depan', '192.168.1.101', 'Pintu Masuk', 'offline'),
('CAM002', 'Camera Belakang', '192.168.1.102', 'Area Parkir', 'offline'),
('CAM003', 'Camera Samping', '192.168.1.103', 'Samping Gedung', 'offline')
ON DUPLICATE KEY UPDATE camera_name = VALUES(camera_name);

-- Verify changes
SELECT 'Cameras table created' as Status;
SELECT * FROM cameras;

SELECT 'Alerts table updated' as Status;
SHOW COLUMNS FROM alerts LIKE 'camera_id';

SELECT 'Detection logs table updated' as Status;
SHOW COLUMNS FROM detection_logs LIKE 'camera_id';

SELECT 'Migration completed successfully!' as Status;