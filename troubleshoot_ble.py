"""
BLE Troubleshooting Script
Helps diagnose BLE connection issues
"""

import asyncio
import sys
from bleak import BleakScanner

print("="*70)
print("BLE Troubleshooting Tool")
print("="*70)
print()

async def scan_all_devices():
    """Scan for ALL BLE devices to see what's available"""
    print("[Step 1] Scanning for ALL BLE devices (15 seconds)...")
    print("This will show every BLE device nearby, not just ESP32")
    print()
    
    try:
        devices = await BleakScanner.discover(timeout=15.0)
        
        if len(devices) == 0:
            print("✗ NO BLE DEVICES FOUND AT ALL")
            print()
            print("This means:")
            print("  1. Bluetooth is disabled on your computer")
            print("  2. Bluetooth adapter is not working")
            print("  3. No BLE devices are nearby")
            print()
            print("Solutions:")
            print("  • Windows: Settings → Bluetooth & devices → Turn ON")
            print("  • Check Device Manager for Bluetooth adapter")
            print("  • Try restarting your computer")
            return
        
        print(f"✓ Found {len(devices)} BLE device(s):")
        print()
        
        esp32_found = False
        for i, d in enumerate(devices, 1):
            name = d.name or "Unknown"
            rssi = d.rssi if hasattr(d, 'rssi') else "N/A"
            
            # Highlight ESP32 devices
            if "ESP32" in name.upper():
                print(f"  {i}. ★ {d.address} : {name} (RSSI: {rssi} dBm) ★")
                esp32_found = True
            else:
                print(f"  {i}. {d.address} : {name} (RSSI: {rssi} dBm)")
        
        print()
        
        if esp32_found:
            print("✓ ESP32 device(s) found!")
            print()
            print("If your device is listed but connection fails:")
            print("  1. Try unplugging and replugging ESP32")
            print("  2. Reset ESP32 (press RESET button)")
            print("  3. Re-upload Arduino code")
            print("  4. Check Serial Monitor shows 'BLE ready'")
        else:
            print("✗ No ESP32 devices found")
            print()
            print("Possible reasons:")
            print("  1. ESP32 is not powered on")
            print("  2. Arduino code not uploaded correctly")
            print("  3. BLE initialization failed in Arduino")
            print("  4. ESP32 is too far away (try < 5 meters)")
            print("  5. Device name is different")
            print()
            print("Next steps:")
            print("  1. Check ESP32 OLED display - should show 'READY v2!'")
            print("  2. Open Arduino Serial Monitor (115200 baud)")
            print("  3. Look for '[6/8] Initializing BLE... ✓ BLE ready'")
            print("  4. If BLE init fails, try:")
            print("     - Different USB port")
            print("     - Reset ESP32")
            print("     - Re-upload code")
        
    except Exception as e:
        print(f"✗ Error during scan: {e}")
        print()
        print("This might mean:")
        print("  • Bluetooth adapter driver issue")
        print("  • Permission problem")
        print("  • Bluetooth service not running")

async def check_bluetooth_status():
    """Check if Bluetooth is available"""
    print("[Step 0] Checking Bluetooth availability...")
    print()
    
    try:
        # Try a quick scan to see if Bluetooth works at all
        devices = await BleakScanner.discover(timeout=2.0)
        print("✓ Bluetooth is working on this computer")
        print()
        return True
    except Exception as e:
        print(f"✗ Bluetooth check failed: {e}")
        print()
        print("Bluetooth might not be available or enabled")
        print()
        return False

async def main():
    # Check Bluetooth first
    bt_ok = await check_bluetooth_status()
    
    if not bt_ok:
        print("Please enable Bluetooth and try again")
        return
    
    # Scan for all devices
    await scan_all_devices()
    
    print()
    print("="*70)
    print("Troubleshooting Complete")
    print("="*70)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\nScan cancelled")
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        print("\nPlease check:")
        print("  1. Python version (need 3.9+)")
        print("  2. bleak library installed: pip install bleak")
        print("  3. Bluetooth drivers up to date")
