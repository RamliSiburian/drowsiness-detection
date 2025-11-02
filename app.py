from flask import Flask, request, jsonify, render_template, send_file, send_from_directory
from flask_cors import CORS
from datetime import datetime
import mysql.connector
from mysql.connector import Error
import os
import io
import csv
from werkzeug.utils import secure_filename
import base64

app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Database Configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',  # Ganti dengan password MySQL Anda
    'database': 'drowsiness_detection'
}

def get_db_connection():
    """Create database connection"""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        return connection
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

def init_database():
    """Initialize database and tables"""
    try:
        # Connect without database first
        connection = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password']
        )
        cursor = connection.cursor()
        
        # Create database
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']}")
        cursor.execute(f"USE {DB_CONFIG['database']}")
        
        # Create drivers table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS drivers (
                id INT AUTO_INCREMENT PRIMARY KEY,
                driver_name VARCHAR(100) NOT NULL,
                employee_id VARCHAR(50) UNIQUE NOT NULL,
                phone VARCHAR(20),
                email VARCHAR(100),
                photo_path VARCHAR(255),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                status ENUM('active', 'inactive') DEFAULT 'active'
            )
        """)
        
        # Create cameras table - NEW!
        cursor.execute("""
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
                FOREIGN KEY (current_driver_id) REFERENCES drivers(id) ON DELETE SET NULL
            )
        """)
        
        # Create alerts table with camera_id
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS alerts (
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
                INDEX idx_camera_id (camera_id)
            )
        """)
        
        # Create detection_logs table for detailed tracking
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS detection_logs (
                id INT AUTO_INCREMENT PRIMARY KEY,
                camera_id VARCHAR(50),
                driver_id INT,
                detection_type ENUM('drowsy', 'alert', 'yawning', 'eyes_closed') NOT NULL,
                confidence FLOAT,
                duration INT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (driver_id) REFERENCES drivers(id) ON DELETE CASCADE,
                INDEX idx_camera_id (camera_id)
            )
        """)
        
        connection.commit()
        print("✅ Database initialized successfully")
        
    except Error as e:
        print(f"❌ Error initializing database: {e}")
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/admin')
def admin():
    return render_template('admin.html')

@app.route('/reports')
def reports():
    return render_template('reports.html')

@app.route('/api/drivers', methods=['GET', 'POST'])
def drivers():
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    cursor = connection.cursor(dictionary=True)
    
    try:
        if request.method == 'POST':
            # Handle file upload
            photo_path = None
            if 'photo' in request.files:
                file = request.files['photo']
                if file and allowed_file(file.filename):
                    filename = secure_filename(f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}")
                    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                    file.save(filepath)
                    photo_path = f"uploads/{filename}"
            
            # Get form data
            driver_name = request.form.get('driver_name')
            employee_id = request.form.get('employee_id')
            phone = request.form.get('phone')
            email = request.form.get('email')
            
            # Insert into database
            query = """
                INSERT INTO drivers (driver_name, employee_id, phone, email, photo_path)
                VALUES (%s, %s, %s, %s, %s)
            """
            cursor.execute(query, (driver_name, employee_id, phone, email, photo_path))
            connection.commit()
            
            return jsonify({
                'status': 'success',
                'message': 'Driver added successfully',
                'driver_id': cursor.lastrowid
            }), 201
            
        else:  # GET
            cursor.execute("SELECT * FROM drivers ORDER BY created_at DESC")
            drivers_list = cursor.fetchall()
            return jsonify({'drivers': drivers_list})
            
    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close()
        connection.close()

@app.route('/api/drivers/<int:driver_id>', methods=['GET', 'PUT', 'DELETE'])
def driver_detail(driver_id):
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    cursor = connection.cursor(dictionary=True)
    
    try:
        if request.method == 'GET':
            cursor.execute("SELECT * FROM drivers WHERE id = %s", (driver_id,))
            driver = cursor.fetchone()
            if driver:
                return jsonify(driver)
            return jsonify({'error': 'Driver not found'}), 404
            
        elif request.method == 'PUT':
            # Update driver
            data = request.json
            query = """
                UPDATE drivers 
                SET driver_name = %s, phone = %s, email = %s, status = %s
                WHERE id = %s
            """
            cursor.execute(query, (
                data.get('driver_name'),
                data.get('phone'),
                data.get('email'),
                data.get('status', 'active'),
                driver_id
            ))
            connection.commit()
            return jsonify({'status': 'success', 'message': 'Driver updated'})
            
        elif request.method == 'DELETE':
            cursor.execute("DELETE FROM drivers WHERE id = %s", (driver_id,))
            connection.commit()
            return jsonify({'status': 'success', 'message': 'Driver deleted'})
            
    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close()
        connection.close()

@app.route('/api/alert', methods=['POST'])
def receive_alert():
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    cursor = connection.cursor()
    
    try:
        data = request.json
        camera_id = data.get('camera_id', 'unknown')
        
        # Update camera status and last heartbeat
        cursor.execute("""
            INSERT INTO cameras (camera_id, camera_name, status, last_heartbeat, current_driver_id)
            VALUES (%s, %s, 'online', NOW(), %s)
            ON DUPLICATE KEY UPDATE 
                status = 'online',
                last_heartbeat = NOW(),
                current_driver_id = VALUES(current_driver_id)
        """, (camera_id, data.get('camera_name', camera_id), data.get('driver_id')))
        
        # Insert alert
        query = """
            INSERT INTO alerts (camera_id, driver_id, driver_name, vehicle_number, status, confidence)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        cursor.execute(query, (
            camera_id,
            data.get('driver_id'),
            data.get('driver_name'),
            data.get('vehicle_number'),
            data.get('status'),
            data.get('confidence')
        ))
        connection.commit()
        
        print(f"🚨 [{camera_id}] {data.get('status')} | {data.get('driver_name')} | {data.get('confidence', 0)*100:.1f}%")
        
        return jsonify({'status': 'success'}), 200
    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close()
        connection.close()

@app.route('/api/cameras', methods=['GET', 'POST'])
def cameras():
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    cursor = connection.cursor(dictionary=True)
    
    try:
        if request.method == 'POST':
            data = request.json
            query = """
                INSERT INTO cameras (camera_id, camera_name, ip_address, location)
                VALUES (%s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    camera_name = VALUES(camera_name),
                    ip_address = VALUES(ip_address),
                    location = VALUES(location)
            """
            cursor.execute(query, (
                data.get('camera_id'),
                data.get('camera_name'),
                data.get('ip_address'),
                data.get('location')
            ))
            connection.commit()
            return jsonify({'status': 'success'}), 201
        else:
            # Get all cameras with current driver info
            query = """
                SELECT 
                    c.*,
                    d.driver_name,
                    d.employee_id,
                    TIMESTAMPDIFF(SECOND, c.last_heartbeat, NOW()) as seconds_since_heartbeat
                FROM cameras c
                LEFT JOIN drivers d ON c.current_driver_id = d.id
                ORDER BY c.status DESC, c.camera_name
            """
            cursor.execute(query)
            cameras_list = cursor.fetchall()
            
            # Mark cameras as offline if no heartbeat for > 30 seconds
            for camera in cameras_list:
                if camera['seconds_since_heartbeat'] and camera['seconds_since_heartbeat'] > 30:
                    if camera['status'] == 'online':
                        cursor.execute(
                            "UPDATE cameras SET status = 'offline' WHERE id = %s",
                            (camera['id'],)
                        )
                        camera['status'] = 'offline'
            
            connection.commit()
            return jsonify({'cameras': cameras_list})
    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close()
        connection.close()

@app.route('/api/cameras/<camera_id>/alerts')
def get_camera_alerts(camera_id):
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    cursor = connection.cursor(dictionary=True)
    
    try:
        limit = request.args.get('limit', 20)
        cursor.execute("""
            SELECT * FROM alerts 
            WHERE camera_id = %s 
            ORDER BY alert_time DESC 
            LIMIT %s
        """, (camera_id, limit))
        alerts = cursor.fetchall()
        return jsonify({'alerts': alerts})
    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close()
        connection.close()

@app.route('/api/cameras/<camera_id>/assign', methods=['POST'])
def assign_driver_to_camera(camera_id):
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    cursor = connection.cursor()
    
    try:
        data = request.json
        driver_id = data.get('driver_id')
        
        cursor.execute("""
            UPDATE cameras 
            SET current_driver_id = %s 
            WHERE camera_id = %s
        """, (driver_id, camera_id))
        connection.commit()
        
        return jsonify({'status': 'success', 'message': 'Driver assigned to camera'})
    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close()
        connection.close()

@app.route('/api/alerts')
def get_alerts():
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    cursor = connection.cursor(dictionary=True)
    
    try:
        limit = int(request.args.get('limit', 50))
        query = "SELECT * FROM alerts ORDER BY alert_time DESC LIMIT %s"
        cursor.execute(query, (limit,))
        alerts = cursor.fetchall()
        return jsonify({'alerts': alerts})
    except Error as e:
        print(f"Get alerts error: {str(e)}")
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close()
        connection.close()

@app.route('/api/reports')
def get_reports():
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    cursor = connection.cursor(dictionary=True)
    
    try:
        # Get filter parameters
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        driver_id = request.args.get('driver_id')
        
        query = """
            SELECT 
                a.id,
                a.driver_id,
                a.driver_name,
                a.vehicle_number,
                a.status,
                a.confidence,
                a.alert_time,
                d.employee_id,
                d.phone
            FROM alerts a
            LEFT JOIN drivers d ON a.driver_id = d.id
        """
        
        conditions = []
        params = []
        
        if start_date:
            conditions.append("DATE(a.alert_time) >= %s")
            params.append(start_date)
        
        if end_date:
            conditions.append("DATE(a.alert_time) <= %s")
            params.append(end_date)
        
        if driver_id:
            conditions.append("a.driver_id = %s")
            params.append(int(driver_id))
        
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        
        query += " ORDER BY a.alert_time DESC"
        
        print(f"Query: {query}")
        print(f"Params: {params}")
        
        # Execute query
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        
        reports = cursor.fetchall()
        
        return jsonify({'reports': reports})
    except Error as e:
        print(f"Reports error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close()
        connection.close()

@app.route('/api/reports/export')
def export_reports():
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    cursor = connection.cursor(dictionary=True)
    
    try:
        # Get same filters as reports
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        driver_id = request.args.get('driver_id')
        
        # Simple query without DATE_FORMAT - format in Python instead
        query = """
            SELECT 
                a.id,
                a.driver_name,
                d.employee_id,
                a.vehicle_number,
                a.status,
                a.confidence,
                a.alert_time,
                d.phone
            FROM alerts a
            LEFT JOIN drivers d ON a.driver_id = d.id
        """
        
        conditions = []
        params = []
        
        if start_date:
            conditions.append("DATE(a.alert_time) >= %s")
            params.append(start_date)
        
        if end_date:
            conditions.append("DATE(a.alert_time) <= %s")
            params.append(end_date)
        
        if driver_id:
            conditions.append("a.driver_id = %s")
            params.append(int(driver_id))
        
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        
        query += " ORDER BY a.alert_time DESC"
        
        print(f"Export Query: {query}")
        print(f"Export Params: {params}")
        
        # Execute query
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
            
        reports = cursor.fetchall()
        
        print(f"Reports fetched: {len(reports)}")
        
        # Format data for CSV
        csv_data = []
        for report in reports:
            # Format phone number - tambah tab atau space agar Excel treat as text
            phone_value = report['phone'] or '-'
            if phone_value != '-' and phone_value:
                # Gunakan ="phone" format untuk Excel
                phone_value = f'="{phone_value}"'
            
            csv_row = {
                'Alert ID': report['id'],
                'Driver Name': report['driver_name'] or 'Unknown',
                'Employee ID': report['employee_id'] or '-',
                'Vehicle Number': report['vehicle_number'] or '-',
                'Status': report['status'],
                'Confidence': f"{round(report['confidence'] * 100, 2)}%",
                'Alert Time': report['alert_time'].strftime('%Y-%m-%d %H:%M:%S') if report['alert_time'] else '-',
                'Phone': phone_value
            }
            csv_data.append(csv_row)
        
        # Create CSV
        output = io.StringIO()
        if csv_data:
            fieldnames = ['Alert ID', 'Driver Name', 'Employee ID', 'Vehicle Number', 'Status', 'Confidence', 'Alert Time', 'Phone']
            writer = csv.DictWriter(output, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(csv_data)
        else:
            # If no data, create empty CSV with headers
            fieldnames = ['Alert ID', 'Driver Name', 'Employee ID', 'Vehicle Number', 'Status', 'Confidence', 'Alert Time', 'Phone']
            writer = csv.DictWriter(output, fieldnames=fieldnames)
            writer.writeheader()
        
        # Create response
        output.seek(0)
        csv_content = output.getvalue()
        
        print(f"CSV generated, size: {len(csv_content)} bytes")
        
        return send_file(
            io.BytesIO(csv_content.encode('utf-8-sig')),
            mimetype='text/csv',
            as_attachment=True,
            download_name=f'drowsiness_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        )
        
    except Error as e:
        print(f"Export error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500
    except Exception as e:
        print(f"General export error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close()
        connection.close()

@app.route('/api/stats')
def get_stats():
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    cursor = connection.cursor(dictionary=True)
    
    try:
        stats = {}
        
        # Total drivers
        cursor.execute("SELECT COUNT(*) as count FROM drivers WHERE status = 'active'")
        stats['total_drivers'] = cursor.fetchone()['count']
        
        # Total alerts today
        cursor.execute("SELECT COUNT(*) as count FROM alerts WHERE DATE(alert_time) = CURDATE()")
        stats['alerts_today'] = cursor.fetchone()['count']
        
        # Total alerts this week
        cursor.execute("SELECT COUNT(*) as count FROM alerts WHERE YEARWEEK(alert_time) = YEARWEEK(NOW())")
        stats['alerts_week'] = cursor.fetchone()['count']
        
        # Critical alerts today
        cursor.execute("""
            SELECT COUNT(*) as count FROM alerts 
            WHERE DATE(alert_time) = CURDATE() AND status = 'DROWSY'
        """)
        stats['critical_today'] = cursor.fetchone()['count']
        
        return jsonify(stats)
    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close()
        connection.close()

if __name__ == '__main__':
    print("\n🚗 Drowsiness Detection System")
    print("=" * 50)
    print("Initializing database...")
    init_database()
    print("\n📊 Dashboard: http://127.0.0.1:5000")
    print("👥 Admin: http://127.0.0.1:5000/admin")
    print("📋 Reports: http://127.0.0.1:5000/reports")
    print("=" * 50 + "\n")
    app.run(host='0.0.0.0', port=5000, debug=True)