"""
Quick ESP32 Status Checker
Run this to verify ESP32 is advertising and accessible
"""

import asyncio
from bleak import BleakScanner

DEVICE_NAME = "ESP32-HEALTH"

async def quick_check():
    print("="*60)
    print("ESP32 Quick Status Check")
    print("="*60)
    print()
    print("Scanning for 30 seconds...")
    print("(This is longer than usual to ensure we find the device)")
    print()
    
    devices = await BleakScanner.discover(timeout=30.0)
    
    print(f"Found {len(devices)} total BLE devices")
    print()
    
    esp32_devices = []
    for d in devices:
        name = d.name or "Unknown"
        if "ESP32" in name.upper() or name == DEVICE_NAME:
            esp32_devices.append(d)
            print(f"✓ FOUND: {name}")
            print(f"  Address: {d.address}")
            if hasattr(d, 'rssi'):
                print(f"  Signal: {d.rssi} dBm")
            print()
    
    if len(esp32_devices) == 0:
        print("✗ No ESP32 devices found")
        print()
        print("Please check:")
        print("  1. ESP32 is powered on (USB plugged in)")
        print("  2. OLED display shows 'READY v2!'")
        print("  3. Arduino Serial Monitor shows 'BLE ready'")
        print("  4. ESP32 is within 5 meters")
        print("  5. Press RESET button on ESP32 and try again")
    else:
        print(f"✓ Found {len(esp32_devices)} ESP32 device(s)")
        print()
        print("Your ESP32 is working! You can now run:")
        print("  python ble_blynk_bridge.py")
        print("  or")
        print("  python ble_bridge_webapp.py")

if __name__ == "__main__":
    try:
        asyncio.run(quick_check())
    except KeyboardInterrupt:
        print("\n\nCancelled")
