# 🚗 Drowsiness Detection System - Setup Guide

## 📋 Struktur Folder

```
4_flask_backend/
├── app.py
├── requirements.txt
├── templates/
│   ├── index.html
│   ├── admin.html
│   └── reports.html
├── static/
│   └── uploads/          # Folder untuk foto driver (auto-created)
└── data/                 # Folder backup JSON (optional)
```

## 🔧 Langkah Instalasi

### 1. Install MySQL

**Windows:**

- Download MySQL dari https://dev.mysql.com/downloads/installer/
- Install MySQL Server dan MySQL Workbench
- Catat password root yang Anda buat

**Linux:**

```bash
sudo apt update
sudo apt install mysql-server
sudo mysql_secure_installation
```

**Mac:**

```bash
brew install mysql
brew services start mysql
```

### 2. Setup Database

Buka MySQL command line atau MySQL Workbench dan jalankan:

```sql
CREATE DATABASE drowsiness_detection;
```

**PENTING:** Edit file `app.py` bagian `DB_CONFIG`:

```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'PASSWORD_ANDA',  # Ganti dengan password MySQL Anda
    'database': 'drowsiness_detection'
}
```

### 3. Install Python Dependencies

```bash
# Buat virtual environment (recommended)
python -m venv venv

# Aktifkan virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 4. Jalankan Aplikasi

```bash
python app.py
```

Aplikasi akan otomatis membuat tabel-tabel di database pada saat pertama kali dijalankan.

## 🌐 Akses Aplikasi

Setelah aplikasi berjalan, buka browser:

- **Dashboard:** http://127.0.0.1:5000
- **Driver Management:** http://127.0.0.1:5000/admin
- **Reports:** http://127.0.0.1:5000/reports

## 📊 Struktur Database

### Table: drivers

- `id` - Primary key
- `driver_name` - Nama driver
- `employee_id` - ID karyawan (unique)
- `phone` - Nomor telepon
- `email` - Email
- `photo_path` - Path foto driver
- `created_at` - Waktu registrasi
- `updated_at` - Waktu update terakhir
- `status` - Status (active/inactive)

### Table: alerts

- `id` - Primary key
- `driver_id` - Foreign key ke drivers
- `driver_name` - Nama driver
- `vehicle_number` - Nomor kendaraan
- `status` - Status deteksi (DROWSY/ALERT/YAWNING)
- `confidence` - Tingkat confidence (0-1)
- `alert_time` - Waktu alert
- `location` - Lokasi (optional)

### Table: detection_logs

- `id` - Primary key
- `driver_id` - Foreign key ke drivers
- `detection_type` - Tipe deteksi
- `confidence` - Tingkat confidence
- `duration` - Durasi deteksi
- `timestamp` - Waktu deteksi

## 🔌 Integrasi dengan ESP32

Untuk mengirim data dari ESP32 ke sistem ini, gunakan HTTP POST request:

```cpp
// Contoh ESP32 code
#include <WiFi.h>
#include <HTTPClient.h>

const char* serverUrl = "http://192.168.1.100:5000/api/alert";

void sendAlert(int driverId, String driverName, String status, float confidence) {
  HTTPClient http;
  http.begin(serverUrl);
  http.addHeader("Content-Type", "application/json");

  String jsonData = "{";
  jsonData += "\"driver_id\":" + String(driverId) + ",";
  jsonData += "\"driver_name\":\"" + driverName + "\",";
  jsonData += "\"vehicle_number\":\"VH-001\",";
  jsonData += "\"status\":\"" + status + "\",";
  jsonData += "\"confidence\":" + String(confidence);
  jsonData += "}";

  int httpCode = http.POST(jsonData);
  http.end();
}
```

## 📝 Fitur Aplikasi

### 1. Dashboard (/)

- Menampilkan statistik real-time:
  - Total drivers terdaftar
  - Alert hari ini
  - Alert minggu ini
  - Critical alerts hari ini
- Menampilkan 20 alert terbaru
- Auto-refresh setiap 5 detik

### 2. Driver Management (/admin)

- **Tambah Driver Baru:**
  - Nama driver (required)
  - Employee ID (required, unique)
  - Nomor telepon
  - Email
  - Upload foto driver
  - Preview foto sebelum upload
- **Lihat Daftar Driver:**
  - Photo profile
  - Informasi lengkap driver
  - Status (active/inactive)
  - Tanggal registrasi

### 3. Reports (/reports)

- **Filter:**
  - Rentang tanggal (start date - end date)
  - Filter berdasarkan driver
- **Tabel Report:**
  - ID Alert
  - Nama driver & Employee ID
  - Nomor kendaraan
  - Status deteksi dengan badge warna
  - Confidence dengan progress bar
  - Waktu alert
  - Nomor telepon driver
- **Export CSV:**
  - Download report ke file CSV
  - Nama file: drowsiness_report_YYYYMMDD_HHMMSS.csv
  - Include semua data yang terfilter

## 🎨 UI Features

- **Responsive Design:** Bekerja di desktop, tablet, dan mobile
- **Modern UI:** Gradient background, card design, smooth animations
- **Color Coding:**
  - 🟢 Green: Status ALERT (normal)
  - 🔴 Red: Status DROWSY (critical)
  - 🟡 Yellow: Status YAWNING (warning)
- **Real-time Updates:** Auto-refresh data
- **Live Indicator:** Menunjukkan sistem sedang live update

## 🔐 Security Notes

**PENTING untuk Production:**

1. **Ubah Database Password:**

   - Jangan gunakan password default
   - Gunakan password yang kuat

2. **Enable HTTPS:**

   ```python
   # Gunakan SSL certificate untuk production
   app.run(ssl_context='adhoc')
   ```

3. **Validasi Input:**

   - Sudah ada basic validation di backend
   - Tambahkan rate limiting jika perlu

4. **File Upload Security:**
   - Sudah ada validasi tipe file (png, jpg, jpeg)
   - Max size: 16MB
   - Filename di-sanitize dengan secure_filename()

## 🐛 Troubleshooting

### Error: "Access denied for user 'root'@'localhost'"

**Solusi:**

```bash
# Reset password MySQL
sudo mysql
ALTER USER 'root'@'localhost' IDENTIFIED WITH mysql_native_password BY 'password_baru';
FLUSH PRIVILEGES;
```

### Error: "Can't connect to MySQL server"

**Solusi:**

- Pastikan MySQL service berjalan
- Windows: `net start MySQL80`
- Linux: `sudo service mysql start`
- Mac: `brew services start mysql`

### Error: "No module named 'flask'"

**Solusi:**

```bash
# Pastikan virtual environment aktif
pip install -r requirements.txt
```

### Foto tidak muncul

**Solusi:**

- Pastikan folder `static/uploads/` ada dan writable
- Check permissions: `chmod 755 static/uploads/`

### Port 5000 sudah digunakan

**Solusi:**
Edit `app.py` bagian terakhir:

```python
app.run(host='0.0.0.0', port=5001, debug=True)  # Ganti ke port lain
```

## 📱 API Endpoints

### POST /api/alert

Kirim alert dari ESP32

```json
{
  "driver_id": 1,
  "driver_name": "John Doe",
  "vehicle_number": "B 1234 CD",
  "status": "DROWSY",
  "confidence": 0.95
}
```

### GET /api/alerts?limit=50

Ambil daftar alerts

### POST /api/drivers

Tambah driver baru (multipart/form-data)

### GET /api/drivers

Ambil daftar drivers

### GET /api/stats

Ambil statistik dashboard

### GET /api/reports?start_date=2025-01-01&end_date=2025-01-31&driver_id=1

Ambil report dengan filter

### GET /api/reports/export

Download report dalam format CSV

## 🚀 Deployment Tips

### Deploy ke Server Cloud (DigitalOcean, AWS, dll)

1. **Setup Server:**

```bash
# Update system
sudo apt update && sudo apt upgrade

# Install dependencies
sudo apt install python3-pip mysql-server nginx

# Clone project
git clone your-repo-url
cd 4_flask_backend
```

2. **Setup Gunicorn:**

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

3. **Setup Nginx sebagai reverse proxy:**

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /static {
        alias /path/to/your/static;
    }
}
```

4. **Setup Systemd Service:**

```bash
# /etc/systemd/system/drowsiness.service
[Unit]
Description=Drowsiness Detection App
After=network.target

[Service]
User=www-data
WorkingDirectory=/path/to/app
Environment="PATH=/path/to/venv/bin"
ExecStart=/path/to/venv/bin/gunicorn -w 4 app:app

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable drowsiness
sudo systemctl start drowsiness
```

## 📞 Support

Jika ada pertanyaan atau masalah:

1. Check troubleshooting section di atas
2. Pastikan semua dependencies terinstall
3. Check MySQL connection dan permissions
4. Lihat log error di terminal

## 🎯 Next Steps

Setelah sistem berjalan, Anda bisa:

1. ✅ Tambah driver melalui halaman Admin
2. ✅ Test kirim alert menggunakan Postman atau curl
3. ✅ Lihat reports dan export CSV
4. 🔄 Integrasikan dengan ESP32-CAM untuk deteksi real-time
5. 📧 Tambah notifikasi email/SMS untuk alert critical
6. 📊 Tambah visualisasi grafik untuk analytics

---

**Happy Coding! 🚗💨**
