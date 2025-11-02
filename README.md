# 🚗 Drowsiness Detection System

Sistem monitoring kantuk supir real-time dengan integrasi ESP32-CAM dan dashboard web interaktif.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0-green.svg)
![MySQL](https://img.shields.io/badge/MySQL-8.0-orange.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## ✨ Features

### 🎯 Core Features

- ✅ **Real-time Driver Monitoring** - Deteksi kantuk secara real-time
- ✅ **Driver Management** - CRUD lengkap dengan upload foto
- ✅ **Alert System** - Notifikasi otomatis saat driver mengantuk
- ✅ **Reports & Analytics** - Laporan lengkap dengan filter
- ✅ **CSV Export** - Export data ke spreadsheet
- ✅ **Responsive Design** - Bekerja di desktop, tablet, dan mobile

### 📊 Dashboard Features

- Total drivers terdaftar
- Alert hari ini dan minggu ini
- Critical alerts monitoring
- Live updates setiap 5 detik

### 👥 Driver Management

- Tambah driver dengan foto
- Employee ID unique validation
- Contact information (phone & email)
- Status management (active/inactive)
- Photo preview sebelum upload

### 📋 Reports

- Filter berdasarkan tanggal
- Filter berdasarkan driver
- Tabel interaktif dengan sorting
- Confidence level dengan progress bar
- Export ke CSV

## 🚀 Quick Start

### Prerequisites

```bash
- Python 3.8+
- MySQL 8.0+
- pip (Python package manager)
```

### Installation

1. **Clone repository**

```bash
git clone <your-repo-url>
cd 4_flask_backend
```

2. **Install dependencies**

```bash
pip install -r requirements.txt
```

3. **Setup MySQL Database**

```bash
mysql -u root -p < database_schema.sql
```

4. **Configure database**
   Edit `app.py`:

```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'your_password',  # Ganti dengan password Anda
    'database': 'drowsiness_detection'
}
```

5. **Run application**

```bash
python app.py
```

6. **Access aplikasi**

- Dashboard: http://127.0.0.1:5000
- Driver Management: http://127.0.0.1:5000/admin
- Reports: http://127.0.0.1:5000/reports

## 📁 Project Structure

```
4_flask_backend/
├── app.py                      # Main Flask application
├── requirements.txt            # Python dependencies
├── database_schema.sql         # Database schema
├── test_api.py                # API testing script
├── README.md                  # This file
├── SETUP_GUIDE.md            # Detailed setup guide
├── .gitignore                # Git ignore rules
├── templates/
│   ├── index.html            # Dashboard
│   ├── admin.html            # Driver management
│   └── reports.html          # Reports page
├── static/
│   └── uploads/              # Driver photos
└── data/                     # Backup JSON files (optional)
```

## 🔌 API Endpoints

### Drivers

- `GET /api/drivers` - Get all drivers
- `POST /api/drivers` - Add new driver (multipart/form-data)
- `GET /api/drivers/<id>` - Get driver by ID
- `PUT /api/drivers/<id>` - Update driver
- `DELETE /api/drivers/<id>` - Delete driver

### Alerts

- `POST /api/alert` - Send alert from ESP32
- `GET /api/alerts?limit=50` - Get recent alerts

### Reports

- `GET /api/reports?start_date=&end_date=&driver_id=` - Get filtered reports
- `GET /api/reports/export` - Export reports to CSV

### Statistics

- `GET /api/stats` - Get dashboard statistics

## 📱 ESP32 Integration

### Example Arduino Code

```cpp
#include <WiFi.h>
#include <HTTPClient.h>

const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";
const char* serverUrl = "http://YOUR_SERVER_IP:5000/api/alert";

void sendAlert(int driverId, String driverName, String status, float confidence) {
  if (WiFi.status() == WL_CONNECTED) {
    HTTPClient http;
    http.begin(serverUrl);
    http.addHeader("Content-Type", "application/json");

    String jsonData = "{";
    jsonData += "\"driver_id\":" + String(driverId) + ",";
    jsonData += "\"driver_name\":\"" + driverName + "\",";
    jsonData += "\"vehicle_number\":\"B 1234 CD\",";
    jsonData += "\"status\":\"" + status + "\",";
    jsonData += "\"confidence\":" + String(confidence);
    jsonData += "}";

    int httpCode = http.POST(jsonData);

    if (httpCode > 0) {
      Serial.println("Alert sent successfully");
    }

    http.end();
  }
}

void setup() {
  Serial.begin(115200);
  WiFi.begin(ssid, password);

  while (WiFi.status() != WL_CONNECTED) {
    delay(1000);
    Serial.println("Connecting to WiFi...");
  }

  Serial.println("Connected to WiFi");
}

void loop() {
  // Your drowsiness detection logic here
  // If drowsy detected:
  sendAlert(1, "Ahmad Rizki", "DROWSY", 0.95);

  delay(5000);
}
```

## 🧪 Testing

Run API tests:

```bash
python test_api.py
```

Manual testing dengan curl:

```bash
# Test send alert
curl -X POST http://localhost:5000/api/alert \
  -H "Content-Type: application/json" \
  -d '{
    "driver_id": 1,
    "driver_name": "Test Driver",
    "vehicle_number": "B 1234 CD",
    "status": "DROWSY",
    "confidence": 0.95
  }'

# Test get alerts
curl http://localhost:5000/api/alerts?limit=10

# Test get drivers
curl http://localhost:5000/api/drivers

# Test get stats
curl http://localhost:5000/api/stats
```

## 📸 Screenshots

### Dashboard

- Real-time statistics cards
- Recent alerts with color coding
- Live update indicator

### Driver Management

- Add driver form with photo upload
- Photo preview
- Driver list with profile pictures
- Status badges

### Reports

- Date range filter
- Driver filter
- Interactive table
- Export to CSV button

## 🎨 UI/UX Features

- **Modern Design** - Gradient backgrounds, card layouts
- **Color Coding** - Visual indicators untuk status
  - 🟢 Green: Normal/Alert
  - 🔴 Red: Critical/Drowsy
  - 🟡 Yellow: Warning/Yawning
- **Responsive** - Mobile-friendly design
- **Smooth Animations** - Hover effects, transitions
- **Real-time Updates** - Auto-refresh data
- **Loading States** - User feedback saat loading

## 🔐 Security

### Implemented

- ✅ File upload validation (type & size)
- ✅ Secure filename handling
- ✅ SQL injection prevention (parameterized queries)
- ✅ CORS enabled for API access
- ✅ Input sanitization

### Recommendations for Production

- 🔒 Enable HTTPS/SSL
- 🔒 Add user authentication (login system)
- 🔒 Implement rate limiting
- 🔒 Add API key authentication
- 🔒 Regular database backups
- 🔒 Environment variables for sensitive data

## 📊 Database Schema

### drivers

| Column      | Type         | Description        |
| ----------- | ------------ | ------------------ |
| id          | INT          | Primary key        |
| driver_name | VARCHAR(100) | Driver name        |
| employee_id | VARCHAR(50)  | Unique employee ID |
| phone       | VARCHAR(20)  | Phone number       |
| email       | VARCHAR(100) | Email address      |
| photo_path  | VARCHAR(255) | Path to photo      |
| created_at  | TIMESTAMP    | Registration date  |
| updated_at  | TIMESTAMP    | Last update        |
| status      | ENUM         | active/inactive    |

### alerts

| Column         | Type         | Description            |
| -------------- | ------------ | ---------------------- |
| id             | INT          | Primary key            |
| driver_id      | INT          | Foreign key to drivers |
| driver_name    | VARCHAR(100) | Driver name            |
| vehicle_number | VARCHAR(50)  | Vehicle number         |
| status         | VARCHAR(50)  | Alert status           |
| confidence     | FLOAT        | Confidence score (0-1) |
| alert_time     | TIMESTAMP    | Alert timestamp        |
| location       | VARCHAR(255) | Location (optional)    |

### detection_logs

| Column         | Type      | Description            |
| -------------- | --------- | ---------------------- |
| id             | INT       | Primary key            |
| driver_id      | INT       | Foreign key to drivers |
| detection_type | ENUM      | Type of detection      |
| confidence     | FLOAT     | Confidence score       |
| duration       | INT       | Duration in seconds    |
| timestamp      | TIMESTAMP | Detection time         |

## 🛠 Troubleshooting

### Common Issues

**1. Database Connection Error**

```bash
# Check MySQL service
sudo service mysql status

# Start MySQL
sudo service mysql start

# Test connection
mysql -u root -p
```

**2. Port Already in Use**

```bash
# Find process using port 5000
lsof -i :5000

# Kill process
kill -9 <PID>

# Or change port in app.py
```

**3. Module Not Found**

```bash
# Reinstall dependencies
pip install -r requirements.txt

# Or install specific module
pip install flask flask-cors mysql-connector-python
```

**4. Photo Upload Not Working**

```bash
# Check folder permissions
chmod 755 static/uploads

# Create folder if not exists
mkdir -p static/uploads
```

**5. CORS Error**

```python
# Already configured in app.py
# If still issues, update CORS settings:
CORS(app, resources={r"/api/*": {"origins": "*"}})
```

## 📈 Performance Tips

### Optimization

- **Database Indexing** - Already implemented on key columns
- **Pagination** - Use limit parameter in API calls
- **Caching** - Implement Redis for frequently accessed data
- **Image Compression** - Compress uploaded photos
- **Database Connection Pool** - Use SQLAlchemy for better connection handling

### Monitoring

- Monitor database size regularly
- Clean old alerts (older than 90 days)
- Check slow queries
- Monitor API response times

## 🔄 Maintenance

### Regular Tasks

```sql
-- Clean old alerts (run monthly)
DELETE FROM alerts WHERE alert_time < DATE_SUB(NOW(), INTERVAL 90 DAY);

-- Optimize tables (run weekly)
OPTIMIZE TABLE drivers, alerts, detection_logs;

-- Backup database (run daily)
mysqldump -u root -p drowsiness_detection > backup_$(date +%Y%m%d).sql
```

### Backup Strategy

```bash
# Automated backup script
#!/bin/bash
BACKUP_DIR="/path/to/backups"
DATE=$(date +%Y%m%d_%H%M%S)
mysqldump -u root -p drowsiness_detection > "$BACKUP_DIR/backup_$DATE.sql"
find $BACKUP_DIR -name "backup_*.sql" -mtime +30 -delete  # Delete old backups
```

## 🚀 Deployment

### Production Setup

**1. Using Gunicorn**

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

**2. Using Nginx**

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }

    location /static {
        alias /path/to/your/static;
        expires 30d;
    }
}
```

**3. Systemd Service**

```bash
# /etc/systemd/system/drowsiness.service
[Unit]
Description=Drowsiness Detection System
After=network.target

[Service]
User=www-data
WorkingDirectory=/path/to/app
Environment="PATH=/path/to/venv/bin"
ExecStart=/path/to/venv/bin/gunicorn -w 4 -b 0.0.0.0:5000 app:app

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable drowsiness
sudo systemctl start drowsiness
sudo systemctl status drowsiness
```

### Cloud Deployment

**AWS EC2**

- Launch Ubuntu instance
- Install Python, MySQL, Nginx
- Configure security groups (port 80, 443)
- Setup SSL with Let's Encrypt

**DigitalOcean**

- Create droplet (Ubuntu 22.04)
- Follow production setup above
- Use managed database for MySQL

**Heroku**

- Add Procfile: `web: gunicorn app:app`
- Use ClearDB MySQL addon
- Configure environment variables

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👨‍💻 Author

Created with ❤️ for drowsiness detection project

## 🙏 Acknowledgments

- Flask framework
- MySQL database
- ESP32 community
- All contributors

## 📞 Support

Jika ada pertanyaan atau issue:

- 📧 Email: your-email@example.com
- 💬 Issues: Create issue di GitHub
- 📚 Documentation: Read SETUP_GUIDE.md

## 🎯 Roadmap

### v1.1 (Planned)

- [ ] Email notifications untuk critical alerts
- [ ] SMS notifications via Twilio
- [ ] Dashboard analytics dengan charts
- [ ] Multi-language support
- [ ] Dark mode

### v1.2 (Planned)

- [ ] Mobile app (Flutter/React Native)
- [ ] Face recognition untuk driver identification
- [ ] GPS tracking integration
- [ ] Advanced reporting dengan PDF export
- [ ] Admin user management

### v2.0 (Future)

- [ ] Machine learning model training interface
- [ ] Real-time video streaming
- [ ] Multi-vehicle support
- [ ] Fleet management features
- [ ] API documentation dengan Swagger

---

**Built with Python 🐍 | Flask 🌶️ | MySQL 🐬**

_Stay safe on the road! 🚗💨_
