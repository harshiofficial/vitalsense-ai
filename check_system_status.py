"""
Quick System Status Check
"""
import asyncio
from bleak import BleakScanner

async def check_esp32():
    print("Scanning for ESP32-HEALTH...")
    devices = await BleakScanner.discover(timeout=10.0)
    
    found = False
    for d in devices:
        if (d.name or "") == "ESP32-HEALTH":
            print(f"✓ Found ESP32-HEALTH at {d.address}")
            found = True
            break
    
    if not found:
        print("✗ ESP32-HEALTH not found")
        print("\nTroubleshooting:")
        print("1. Check if ESP32 is powered on")
        print("2. Check OLED display shows 'READY'")
        print("3. Press RESET button on ESP32")
        print("4. Upload improved_sensor_accuracy.ino to ESP32")
    
    return found

if __name__ == "__main__":
    asyncio.run(check_esp32())
