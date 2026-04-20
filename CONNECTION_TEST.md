# Connection Test Checklist

## Step 1: Verify ESP32 Hardware ✓

### Upload Arduino Code
1. Open Arduino IDE
2. Load your current code (the one you provided)
3. Select Board: **ESP32 Dev Module**
4. Select Port: Your ESP32 COM port
5. Click **Upload**

### Check Serial Monitor
Open Serial Monitor (115200 baud) and verify you see:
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

BLE Payload Format: HR,SpO2,Temp,AccX,AccY,AccZ,Red,IR
```

### Check OLED Display
OLED should show:
```
READY v2!
Place finger...
BLE: OFF
```

### Place Finger on MAX30100
After placing finger, OLED should show:
```
HR: 75
SpO2: 98%
Temp: 25.0 C
Red:45000 IR:42000
BLE: OFF
```

Serial Monitor should show:
```
♥ Beat!
BLE: 75.0,98.0,25.0,0.01,0.02,0.98,45000,42000
```

---

## Step 2: Test BLE Connection 🔵

### Run BLE Test Script
```bash
# Activate Python environment
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux

# Run test
python test_ble_connection.py
```

### Expected Output
```
============================================================
ESP32-HEALTH BLE Connection Test
============================================================

[1/3] Scanning for BLE devices...

Found 5 devices:
  - XX:XX:XX:XX:XX:XX : ESP32-HEALTH
    ✓ Target device found!

[2/3] Connecting to XX:XX:XX:XX:XX:XX...
✓ Connected: True

[3/3] Starting data stream...
============================================================
Live Data (Press Ctrl+C to stop):
============================================================

✓ Received: 75.0,98.0,25.0,0.01,0.02,0.98,45000,42000
  ├─ Heart Rate: 75.0 BPM
  ├─ SpO2: 98.0%
  ├─ Temperature: 25.0°C
  ├─ Accelerometer: X=0.01, Y=0.02, Z=0.98
  └─ PPG: Red=45000, IR=42000
```

### Troubleshooting
If device not found:
- [ ] Check ESP32 is powered on
- [ ] Verify OLED shows "READY v2!"
- [ ] Enable Bluetooth on computer
- [ ] Move ESP32 closer (< 5m)
- [ ] Check Arduino Serial Monitor shows "BLE ready"

If connection fails:
- [ ] Reset ESP32
- [ ] Close other BLE programs
- [ ] Try different USB port
- [ ] Check BLE is not paired in Windows settings

---

## Step 3: Test ML Predictions 🧠

### Run BLE Bridge with ML
```bash
python ble_bridge_webapp.py
```

### Expected Output
```
======================================================================
HemaPulse AI - BLE Bridge for Web Application
======================================================================

Loading ML Models...
✓ Hemoglobin model loaded
✓ Classifier loaded (Accuracy: 98.7%)

[1/3] Scanning for 'ESP32-HEALTH'...

Found 5 devices:
  - XX:XX:XX:XX:XX:XX : ESP32-HEALTH
    ✓ Target found!

[2/3] Connecting to XX:XX:XX:XX:XX:XX...
✓ Connected: True

[3/3] Starting data stream...
======================================================================
User Profile: Age=25, Gender=Male
======================================================================
Waiting for data... (Press Ctrl+C to stop)

[BLE] Received: 75.0,98.0,25.0,0.01,0.02,0.98,45000,42000
  ├─ HR: 75.0 BPM | SpO2: 98.0% | Temp: 25.0°C
  ├─ Activity: 0.98g
  └─ PPG: Red=45000 IR=42000
  [ML] Predicted Hemoglobin: 13.5 g/dL
  [ML] Status: Healthy (Hb=13.5)
```

### Check Output File
A file `latest_sensor_data.json` should be created:
```json
{
  "timestamp": "2024-02-11T10:30:45.123456",
  "connected": true,
  "sensor_data": {
    "heartRate": 75.0,
    "spO2": 98.0,
    "temperature": 25.0,
    "motion": {
      "x": 0.01,
      "y": 0.02,
      "z": 0.98,
      "detected": false
    },
    "redIntensity": 45000,
    "irIntensity": 42000,
    "perfusionIndex": 93.33,
    "ratioRedIr": 1.071
  },
  "predictions": {
    "hemoglobin": 13.5,
    "anemiaType": "Healthy / Normal",
    "anemiaTypeId": 0,
    "confidence": 100.0
  }
}
```

---

## Step 4: Test Web Application 🌐

### Start Web App
```bash
# New terminal
npm run dev
```

### Open Browser
Navigate to: http://localhost:3000

### Check Dashboard
- [ ] Dashboard loads
- [ ] Navigation works
- [ ] Charts display
- [ ] No console errors

### Manual Data Entry (Diagnostic Lab)
1. Go to "Diagnostic Lab" page
2. Enter values:
   - Hemoglobin: 13.5
   - MCV: 88
   - Heart Rate: 75
   - SpO2: 98
   - Perfusion Index: 1.2
   - Age: 25
3. Click "Run Diagnostic Engine"
4. Should see prediction result

---

## Step 5: Full System Test 🚀

### Run All Components
```bash
# Terminal 1: BLE Bridge
python ble_bridge_webapp.py

# Terminal 2: Web App
npm run dev

# Terminal 3 (Optional): ML API Server
python ml_api_server.py
```

### Verify Data Flow
1. **ESP32** → Check Serial Monitor shows BLE transmissions
2. **BLE Bridge** → Check terminal shows received data + predictions
3. **File System** → Check `latest_sensor_data.json` updates
4. **Web App** → Check dashboard (manual refresh to see data)

---

## Common Issues & Solutions

### Issue: "Device 'ESP32-HEALTH' NOT FOUND"
**Solution:**
- Power cycle ESP32
- Check OLED shows "READY v2!"
- Enable Bluetooth on computer
- Run: `python -m bleak.discover` to list all BLE devices

### Issue: "MAX30100 FAILED"
**Solution:**
- Check I2C connections (SDA=21, SCL=22)
- Verify 3.3V power
- Try different I2C address (0x57 or 0x5F)
- Test with I2C scanner

### Issue: No heart rate detected
**Solution:**
- Clean sensor surface
- Place finger firmly but gently
- Wait 5-10 seconds for stabilization
- Try different finger
- Check LED current setting

### Issue: BLE connection drops
**Solution:**
- Reduce distance to ESP32
- Remove interference sources
- Check battery level
- Increase BLE connection interval

### Issue: ML predictions seem wrong
**Solution:**
- Verify sensor calibration
- Check PPG values are reasonable (Red: 10k-120k, IR: 10k-120k)
- Ensure finger is placed correctly
- Wait for stable readings

---

## Success Criteria ✅

Your system is working correctly if:
- [x] ESP32 Serial Monitor shows sensor readings
- [x] OLED displays live data
- [x] BLE test script receives data
- [x] BLE bridge shows ML predictions
- [x] `latest_sensor_data.json` file updates
- [x] Web app loads without errors
- [x] Manual predictions work in Diagnostic Lab

---

## Next Steps

Once all tests pass:
1. **Real-time Integration** - Add WebSocket to stream data to web app
2. **Historical Data** - Store readings in database
3. **Alerts** - Set up notifications for abnormal values
4. **Calibration** - Fine-tune sensor readings
5. **Deployment** - Deploy web app to production

---

**Need Help?**
- Check [SETUP_GUIDE.md](SETUP_GUIDE.md) for detailed instructions
- Review [TROUBLESHOOTING.md](SETUP_GUIDE.md#troubleshooting) section
- Check Arduino Serial Monitor for errors
- Verify all hardware connections
