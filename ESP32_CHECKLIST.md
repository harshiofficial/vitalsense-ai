# ESP32 Connection Checklist

## ⚠️ Issue: ESP32 Not Detected via BLE

Your ESP32 was working before but now it's not being detected. Let's check everything:

---

## 1. Hardware Checks ⚡

### Power
- [ ] ESP32 is plugged into USB port
- [ ] Blue LED on ESP32 is lit
- [ ] USB cable is data-capable (not charge-only)
- [ ] Try different USB port
- [ ] Try different USB cable

### Display
- [ ] OLED screen is lit
- [ ] OLED shows "READY v2!" or similar
- [ ] If OLED is blank, ESP32 might not be running

---

## 2. Arduino Serial Monitor Check 🔍

### Open Serial Monitor
1. Open Arduino IDE
2. Tools → Serial Monitor
3. Set baud rate to **115200**
4. Press RESET button on ESP32

### Expected Output
```
╔═══════════════════════════════════════════╗
║   HEALTH MONITOR v2 — With Raw PPG       ║
╚═══════════════════════════════════════════╝

[1/8] Initializing I2C...
      ✓ I2C ready

[2/8] Initializing OLED...
      ✓ OLED ready

[3/8] Initializing DHT11...
      ✓ DHT11 ready

[4/8] Initializing MPU6050...
      ✓ MPU6050 connected

[5/8] Initializing MAX30100...
      ✓ MAX30100 ready

[6/8] Initializing BLE...
      ✓ BLE ready (MTU=128)

[7/8] Re-stabilizing MAX30100...
      ✓ MAX30100 stable

[8/8] READY!
```

### If You See Errors
- **"MAX30100 FAILED"** → Check I2C connections
- **BLE initialization hangs** → Reset ESP32, try again
- **No output at all** → Code not uploaded or wrong COM port

---

## 3. Re-upload Arduino Code 📤

Sometimes BLE gets stuck. Try re-uploading:

### Steps
1. Open Arduino IDE
2. Open your code (the one you provided)
3. Tools → Board → ESP32 Dev Module
4. Tools → Port → Select your ESP32 COM port
5. Click **Upload** button
6. Wait for "Done uploading"
7. Open Serial Monitor to verify

### After Upload
- Press RESET button on ESP32
- Check Serial Monitor shows all "✓" marks
- Check OLED shows "READY v2!"

---

## 4. Windows Bluetooth Check 🔵

### Check Bluetooth is ON
1. Windows Settings
2. Bluetooth & devices
3. Toggle Bluetooth **ON**
4. Make sure it says "Bluetooth is on"

### Check Bluetooth Adapter
1. Device Manager (Win + X → Device Manager)
2. Expand "Bluetooth"
3. Should see Bluetooth adapter listed
4. Right-click → Enable (if disabled)
5. Right-click → Update driver (if issues)

### Unpair if Previously Paired
1. Windows Settings → Bluetooth & devices
2. Look for "ESP32-HEALTH" in device list
3. If found, click "..." → Remove device
4. BLE devices should NOT be paired manually

---

## 5. ESP32 Reset Procedure 🔄

Try this reset sequence:

1. **Unplug ESP32** from USB
2. **Wait 10 seconds**
3. **Plug back in**
4. **Press RESET button** on ESP32
5. **Wait 5 seconds** for BLE to initialize
6. **Run test:** `python test_ble_connection.py`

---

## 6. Distance Check 📏

BLE has limited range:
- [ ] ESP32 within **5 meters** of computer
- [ ] No thick walls between ESP32 and computer
- [ ] No microwave ovens running nearby
- [ ] No other strong RF interference

---

## 7. Code Verification ✅

Make sure your Arduino code has:

```cpp
// Device name
BLEDevice::init("ESP32-HEALTH");

// Characteristic UUID
#define CHARACTERISTIC_UUID "abcd1234-5678-1234-5678-abcdef123456"

// MTU
BLEDevice::setMTU(128);

// Start advertising
pAdvertising->start();
```

---

## 8. Alternative: Use USB Serial Instead 🔌

If BLE continues to have issues, you can use USB Serial:

### Modify Arduino Code
```cpp
// In loop(), instead of BLE:
if (Serial.available()) {
  String payload = String(hr, 1) + "," + String(spo2, 1) + "," +
                   String(temp, 1) + "," + String(accelX, 2) + "," +
                   String(accelY, 2) + "," + String(accelZ, 2) + "," +
                   String(rawRed) + "," + String(rawIR);
  Serial.println(payload);
}
```

### Python Serial Reader
```python
import serial
ser = serial.Serial('COM3', 115200)  # Change COM3 to your port
while True:
    line = ser.readline().decode('utf-8').strip()
    print(line)
```

---

## 9. Common Issues & Solutions 🔧

### Issue: "Found 0 devices"
**Cause:** Bluetooth not working or ESP32 not advertising  
**Solution:**
- Enable Bluetooth in Windows
- Reset ESP32
- Re-upload code
- Check Serial Monitor for BLE errors

### Issue: ESP32 found but can't connect
**Cause:** BLE characteristic mismatch or connection timeout  
**Solution:**
- Verify UUIDs match in Arduino and Python
- Increase connection timeout
- Reset ESP32
- Try different computer

### Issue: Connection drops frequently
**Cause:** Weak signal or interference  
**Solution:**
- Move ESP32 closer
- Remove interference sources
- Check power supply is stable
- Add delay in Arduino loop

### Issue: Data corrupted or incomplete
**Cause:** MTU too small or buffer overflow  
**Solution:**
- Verify MTU=128 in Arduino
- Check payload size < 128 bytes
- Add delay between transmissions

---

## 10. Quick Test Commands 🧪

### Test 1: Check Bluetooth
```bash
python troubleshoot_ble.py
```
Should show list of BLE devices

### Test 2: Check ESP32
```bash
python test_ble_connection.py
```
Should connect to ESP32-HEALTH

### Test 3: Check Serial
Open Arduino Serial Monitor, should see:
```
BLE: 75.0,98.0,27.3,0.24,0.35,1.01,45000,42000
```

---

## 11. Last Resort: Factory Reset ESP32 🏭

If nothing works:

1. **Erase Flash:**
   ```bash
   # In Arduino IDE
   Tools → Erase Flash → All Flash Contents
   ```

2. **Re-upload Code**

3. **Power Cycle**

4. **Test Again**

---

## Success Indicators ✅

Your ESP32 is working correctly if:
- [x] OLED shows "READY v2!"
- [x] Serial Monitor shows "✓ BLE ready (MTU=128)"
- [x] Serial Monitor shows "BLE: [data]" every second
- [x] `python troubleshoot_ble.py` finds ESP32-HEALTH
- [x] `python test_ble_connection.py` connects successfully

---

## Still Not Working? 🆘

Try these in order:

1. **Different Computer** - Test if BLE works on another PC
2. **Different ESP32** - Test if hardware is faulty
3. **USB Serial** - Use serial connection instead of BLE
4. **WiFi Alternative** - Use WiFi instead of BLE (requires code changes)

---

## Contact Points 📞

If you've tried everything:
1. Check Arduino Serial Monitor output
2. Note any error messages
3. Check OLED display status
4. Verify Bluetooth is enabled
5. Try USB Serial as alternative

---

**Most Common Fix:** Reset ESP32 and re-upload code! 🔄
