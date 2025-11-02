"""
Script untuk testing API Drowsiness Detection System
Jalankan setelah app.py berjalan
"""

import requests
import json
import time
import random

BASE_URL = "http://127.0.0.1:5000"

def test_add_driver():
    """Test menambah driver baru"""
    print("\n📝 Testing Add Driver...")
    
    # Simulasi data driver
    data = {
        'driver_name': 'Budi Santoso',
        # 'employee_id': f'EMP{random.randint(1000, 9999)}',
        'employee_id': 'EMP5580',
        'phone': '+6281234567890',
        'email': 'budi.santoso@example.com'
    }
    
    # Jika ada file foto, uncomment ini:
    # files = {'photo': open('path/to/photo.jpg', 'rb')}
    # response = requests.post(f"{BASE_URL}/api/drivers", data=data, files=files)
    
    response = requests.post(f"{BASE_URL}/api/drivers", data=data)
    
    if response.status_code == 201:
        result = response.json()
        print(f"✅ Driver berhasil ditambahkan! ID: {result.get('driver_id')}")
        return result.get('driver_id')
    else:
        print(f"❌ Error: {response.json()}")
        return None

def test_get_drivers():
    """Test mengambil daftar drivers"""
    print("\n👥 Testing Get Drivers...")
    
    response = requests.get(f"{BASE_URL}/api/drivers")
    
    if response.status_code == 200:
        drivers = response.json()['drivers']
        print(f"✅ Total drivers: {len(drivers)}")
        for driver in drivers[:3]:  # Show first 3
            print(f"   - {driver['driver_name']} ({driver['employee_id']})")
        return drivers
    else:
        print(f"❌ Error: {response.json()}")
        return []

def test_send_alert(driver_id=None, driver_name="Unknown"):
    """Test mengirim alert"""
    print("\n🚨 Testing Send Alert...")
    
    statuses = ['DROWSY', 'ALERT', 'YAWNING']
    
    alert_data = {
        'driver_id': driver_id,
        'driver_name': driver_name,
        'vehicle_number': f'B {random.randint(1000, 9999)} ABC',
        'status': random.choice(statuses),
        'confidence': round(random.uniform(0.7, 0.99), 2)
    }
    
    response = requests.post(
        f"{BASE_URL}/api/alert",
        json=alert_data,
        headers={'Content-Type': 'application/json'}
    )
    
    if response.status_code == 200:
        print(f"✅ Alert berhasil dikirim!")
        print(f"   Status: {alert_data['status']}")
        print(f"   Confidence: {alert_data['confidence']*100:.1f}%")
    else:
        print(f"❌ Error: {response.json()}")

def test_get_alerts():
    """Test mengambil daftar alerts"""
    print("\n📋 Testing Get Alerts...")
    
    response = requests.get(f"{BASE_URL}/api/alerts?limit=5")
    
    if response.status_code == 200:
        alerts = response.json()['alerts']
        print(f"✅ Total alerts: {len(alerts)}")
        for alert in alerts[:3]:
            print(f"   - {alert['driver_name']}: {alert['status']} ({alert['confidence']*100:.1f}%)")
    else:
        print(f"❌ Error: {response.json()}")

def test_get_stats():
    """Test mengambil statistik"""
    print("\n📊 Testing Get Stats...")
    
    response = requests.get(f"{BASE_URL}/api/stats")
    
    if response.status_code == 200:
        stats = response.json()
        print(f"✅ Statistics:")
        print(f"   Total Drivers: {stats['total_drivers']}")
        print(f"   Alerts Today: {stats['alerts_today']}")
        print(f"   Alerts This Week: {stats['alerts_week']}")
        print(f"   Critical Today: {stats['critical_today']}")
    else:
        print(f"❌ Error: {response.json()}")

def test_get_reports():
    """Test mengambil reports"""
    print("\n📈 Testing Get Reports...")
    
    # Dengan filter tanggal
    params = {
        'start_date': '2025-01-01',
        'end_date': '2025-12-31'
    }
    
    response = requests.get(f"{BASE_URL}/api/reports", params=params)
    
    if response.status_code == 200:
        reports = response.json()['reports']
        print(f"✅ Total reports: {len(reports)}")
    else:
        print(f"❌ Error: {response.json()}")

def simulate_realtime_alerts(driver_id, driver_name, count=5):
    """Simulasi alert real-time"""
    print(f"\n🔄 Simulating {count} real-time alerts...")
    
    for i in range(count):
        print(f"\nAlert {i+1}/{count}")
        test_send_alert(driver_id, driver_name)
        time.sleep(2)  # Delay 2 detik antar alert

def main():
    print("="*60)
    print("🚗 DROWSINESS DETECTION SYSTEM - API TESTING")
    print("="*60)
    
    try:
        # Test 1: Add Driver
        driver_id = test_add_driver()
        time.sleep(1)
        
        # Test 2: Get Drivers
        drivers = test_get_drivers()
        time.sleep(1)
        
        # Gunakan driver yang baru ditambah atau yang sudah ada
        if not driver_id and drivers:
            driver_id = drivers[0]['id']
            driver_name = drivers[0]['driver_name']
        else:
            driver_name = "Budi Santoso"
        
        # Test 3: Send Alert
        test_send_alert(driver_id, driver_name)
        time.sleep(1)
        
        # Test 4: Get Alerts
        test_get_alerts()
        time.sleep(1)
        
        # Test 5: Get Stats
        test_get_stats()
        time.sleep(1)
        
        # Test 6: Get Reports
        test_get_reports()
        
        # Optional: Simulasi multiple alerts
        print("\n" + "="*60)
        choice = input("\n🤔 Mau simulasi real-time alerts? (y/n): ")
        if choice.lower() == 'y':
            count = int(input("Berapa alert? (default 5): ") or 5)
            simulate_realtime_alerts(driver_id, driver_name, count)
        
        print("\n" + "="*60)
        print("✅ All tests completed!")
        print("="*60)
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Tidak bisa connect ke server!")
        print("   Pastikan app.py sedang berjalan di http://127.0.0.1:5000")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")

if __name__ == "__main__":
    main()