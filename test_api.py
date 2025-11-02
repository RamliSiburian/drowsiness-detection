import requests
import json
import time
import random

BASE_URL = "http://127.0.0.1:5000"

def get_driver_by_id(driver_id):
    """Get driver details by ID"""
    try:
        response = requests.get(f"{BASE_URL}/api/drivers")
        if response.status_code == 200:
            drivers = response.json()['drivers']
            for driver in drivers:
                if driver['id'] == driver_id:
                    return driver
        return None
    except Exception as e:
        print(f"Error checking driver: {str(e)}")
        return None

def get_driver_by_employee_id(employee_id):
    """Get driver details by employee ID"""
    try:
        response = requests.get(f"{BASE_URL}/api/drivers")
        if response.status_code == 200:
            drivers = response.json()['drivers']
            for driver in drivers:
                if driver['employee_id'] == employee_id:
                    return driver
        return None
    except Exception as e:
        print(f"Error checking driver: {str(e)}")
        return None

def test_add_driver():
    """Test menambah driver baru"""
    print("\n📝 Testing Add Driver...")
    
    data = {
        'driver_name': 'Budi Santoso',
        'employee_id': 'EMP00012',
        'phone': '+6281234567890',
        'email': 'budi.santoso@example.com'
    }
    
    existing = get_driver_by_employee_id(data['employee_id'])
    if existing:
        print(f"ℹ️  Driver dengan employee_id {data['employee_id']} sudah ada!")
        print(f"   Nama: {existing['driver_name']}, ID: {existing['id']}")
        return existing['id']
    
    response = requests.post(f"{BASE_URL}/api/drivers", data=data)
    
    if response.status_code == 201:
        result = response.json()
        print(f"✅ Driver berhasil ditambahkan! ID: {result.get('driver_id')}")
        return result.get('driver_id')
    else:
        print(f"❌ Error: {response.json()}")
        return None

def test_get_drivers():
    print("\n👥 Testing Get Drivers...")
    
    response = requests.get(f"{BASE_URL}/api/drivers")
    
    if response.status_code == 200:
        drivers = response.json()['drivers']
        print(f"✅ Total drivers: {len(drivers)}")
        for driver in drivers[:3]:  # Show first 3
            print(f"   - {driver['driver_name']} ({driver['employee_id']}) - ID: {driver['id']}")
        return drivers
    else:
        print(f"❌ Error: {response.json()}")
        return []

def ensure_driver_exists(driver_id=None, employee_id=None, driver_name=None):
    print("\n🔍 Checking driver existence...")
    
    if driver_id:
        driver = get_driver_by_id(driver_id)
        if driver:
            print(f"✅ Driver found by ID: {driver['driver_name']} ({driver['employee_id']})")
            return driver['id'], driver['driver_name'], driver
    
    if employee_id:
        driver = get_driver_by_employee_id(employee_id)
        if driver:
            print(f"✅ Driver found by employee_id: {driver['driver_name']} ({driver['employee_id']})")
            return driver['id'], driver['driver_name'], driver
    
    print("⚠️  Driver not found in database. Creating new driver...")
    
    new_driver_data = {
        'driver_name': driver_name or f'Driver {random.randint(1000, 9999)}',
        'employee_id': employee_id or f'EMP{random.randint(1000, 9999)}',
        'phone': f'+628{random.randint(100000000, 999999999)}',
        'email': f'driver{random.randint(100, 999)}@example.com'
    }
    
    response = requests.post(f"{BASE_URL}/api/drivers", data=new_driver_data)
    
    if response.status_code == 201:
        result = response.json()
        new_id = result.get('driver_id')
        print(f"✅ New driver created! ID: {new_id}, Name: {new_driver_data['driver_name']}")
        return new_id, new_driver_data['driver_name'], new_driver_data
    else:
        print(f"❌ Failed to create driver: {response.json()}")
        return None, driver_name or "Unknown", None

def test_send_alert(driver_id=None, employee_id=None, driver_name="Unknown"):
    print("\n🚨 Testing Send Alert...")
    
    checked_id, checked_name, driver_data = ensure_driver_exists(
        driver_id=driver_id,
        employee_id=employee_id,
        driver_name=driver_name
    )
    
    if not checked_id:
        print("❌ Cannot send alert: Driver validation failed")
        return
    
    statuses = ['DROWSY', 'ALERT', 'YAWNING']
    
    alert_data = {
        'driver_id': checked_id,
        'driver_name': checked_name,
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
        print(f"   Driver: {checked_name} (ID: {checked_id})")
        print(f"   Status: {alert_data['status']}")
        print(f"   Confidence: {alert_data['confidence']*100:.1f}%")
        return checked_id, checked_name
    else:
        print(f"❌ Error: {response.json()}")
        return None, None

def test_get_alerts():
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
    print("\n📈 Testing Get Reports...")
    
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

def simulate_realtime_alerts(driver_id=None, employee_id=None, driver_name=None, count=5):
    """Simulasi alert real-time dengan validasi driver"""
    print(f"\n🔄 Simulating {count} real-time alerts...")
    
    checked_id, checked_name, _ = ensure_driver_exists(
        driver_id=driver_id,
        employee_id=employee_id,
        driver_name=driver_name
    )
    
    if not checked_id:
        print("❌ Cannot simulate alerts: Driver validation failed")
        return
    
    for i in range(count):
        print(f"\n{'='*40}")
        print(f"Alert {i+1}/{count}")
        test_send_alert(driver_id=checked_id, driver_name=checked_name)
        if i < count - 1:  
            time.sleep(2)

def test_alert_scenarios():
    """Test berbagai skenario alert"""
    print("\n" + "="*60)
    print("🧪 Testing Different Alert Scenarios")
    print("="*60)
    
    print("\n📍 Scenario 1: Alert dengan driver ID existing")
    drivers = test_get_drivers()
    if drivers:
        test_send_alert(driver_id=drivers[0]['id'])
    time.sleep(1)
    
    print("\n📍 Scenario 2: Alert dengan employee_id existing")
    if drivers:
        test_send_alert(employee_id=drivers[0]['employee_id'])
    time.sleep(1)
    
    print("\n📍 Scenario 3: Alert dengan driver baru (auto-create)")
    test_send_alert(
        employee_id=f'EMP{random.randint(5000, 9999)}',
        driver_name='New Test Driver'
    )
    time.sleep(1)
    
    print("\n📍 Scenario 4: Alert tanpa ID (auto-create random)")
    test_send_alert(driver_name='Random Driver')

def main():
    print("="*60)
    print("🚗 DROWSINESS DETECTION SYSTEM - API TESTING")
    print("   (with automatic driver validation)")
    print("="*60)
    
    try:
        driver_id = test_add_driver()
        time.sleep(1)
        
        drivers = test_get_drivers()
        time.sleep(1)
        
        if not driver_id and drivers:
            driver_id = drivers[0]['id']
            driver_name = drivers[0]['driver_name']
            employee_id = drivers[0]['employee_id']
        else:
            driver_name = "Budi Santoso"
            employee_id = "EMP00012"
        
        result = test_send_alert(driver_id=driver_id, driver_name=driver_name)
        if result[0]:
            driver_id, driver_name = result
        time.sleep(1)
        
        test_get_alerts()
        time.sleep(1)
        
        test_get_stats()
        time.sleep(1)
        
        test_get_reports()
        
        print("\n" + "="*60)
        choice = input("\n🤔 Mau test berbagai skenario alert? (y/n): ")
        if choice.lower() == 'y':
            test_alert_scenarios()
        
        print("\n" + "="*60)
        choice = input("\n🤔 Mau simulasi real-time alerts? (y/n): ")
        if choice.lower() == 'y':
            count = int(input("Berapa alert? (default 5): ") or 5)
            simulate_realtime_alerts(
                driver_id=driver_id, 
                driver_name=driver_name, 
                count=count
            )
        
        print("\n" + "="*60)
        print("✅ All tests completed!")
        print("="*60)
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Tidak bisa connect ke server!")
        print("   Pastikan app.py sedang berjalan di http://127.0.0.1:5000")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()