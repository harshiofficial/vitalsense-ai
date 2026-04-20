"""
Test BLE Connection to ESP32-HEALTH
This script will help you verify if your ESP32 is sending data correctly
"""

import asyncio
from bleak import BleakClient, BleakScanner

DEVICE_NAME = "ESP32-HEALTH"
CHARACTERISTIC_UUID = "abcd1234-5678-1234-5678-abcdef123456"

print("="*60)
print("ESP32-HEALTH BLE Connection Test")
print("="*60)
print()

async def notification_handler(sender, data):
    """Handle incoming BLE data"""
    try:
        payload = data.decode('utf-8').strip()
        print(f"✓ Received: {payload}")
        
        # Parse the data
        values = payload.split(',')
        if len(values) >= 8:
            hr, spo2, temp, ax, ay, az, red, ir = values[:8]
            print(f"  ├─ Heart Rate: {hr} BPM")
            print(f"  ├─ SpO2: {spo2}%")
            print(f"  ├─ Temperature: {temp}°C")
            print(f"  ├─ Accelerometer: X={ax}, Y={ay}, Z={az}")
            print(f"  └─ PPG: Red={red}, IR={ir}")
            print()
        else:
            print(f"  ⚠ Incomplete data (expected 8 values, got {len(values)})")
            print()
            
    except Exception as e:
        print(f"✗ Error parsing data: {e}")
        print()

async def main():
    print("[1/3] Scanning for BLE devices...")
    devices = await BleakScanner.discover(timeout=10.0)
    
    found_target = None
    print(f"\nFound {len(devices)} devices:")
    for d in devices:
        name = d.name or "Unknown"
        print(f"  - {d.address} : {name}")
        if name == DEVICE_NAME:
            found_target = d
            print(f"    ✓ Target device found!")
    
    if not found_target:
        print(f"\n✗ ERROR: Device '{DEVICE_NAME}' NOT FOUND")
        print("\nTroubleshooting:")
        print("  1. Make sure ESP32 is powered on")
        print("  2. Check if OLED shows 'READY v2!'")
        print("  3. Verify Bluetooth is enabled on your computer")
        print("  4. Try moving ESP32 closer")
        print("  5. Check Arduino Serial Monitor for 'BLE ready' message")
        return
    
    print(f"\n[2/3] Connecting to {found_target.address}...")
    
    try:
        async with BleakClient(found_target, timeout=15.0) as client:
            print(f"✓ Connected: {client.is_connected}")
            
            print(f"\n[3/3] Starting data stream...")
            print("="*60)
            print("Live Data (Press Ctrl+C to stop):")
            print("="*60)
            print()
            
            await client.start_notify(CHARACTERISTIC_UUID, notification_handler)
            
            # Keep receiving data
            counter = 0
            while True:
                await asyncio.sleep(1)
                counter += 1
                
                # Show connection status every 10 seconds
                if counter % 10 == 0:
                    print(f"[Status] Still connected, {counter}s elapsed...")
                    print()
                    
    except Exception as e:
        print(f"\n✗ Connection Error: {e}")
        print("\nTroubleshooting:")
        print("  1. Try resetting ESP32")
        print("  2. Check if another program is using the BLE connection")
        print("  3. Verify the characteristic UUID matches")
        print("  4. Check Arduino Serial Monitor for errors")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n✓ Test stopped by user")
        print("="*60)
