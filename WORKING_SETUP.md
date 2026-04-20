# ✅ Working Setup Guide

Since `ble_blynk_bridge.py` works for you, let's use that as the foundation!

---

## Current Working Configuration

### ✅ What's Working
- ESP32 hardware with sensors
- BLE communication
- `ble_blynk_bridge.py` connects successfully
- ML models loaded and ready

### 🎯 Goal
Connect ESP32 → BLE Bridge → ML Predictions → Web App

---

## Option 1: Use Blynk Bridge (Current Working Method)

### Step 1: Configure Blynk Token
Open `ble_blynk_bridge.py` and update line 13:
```python
BLYNK_AUTH_TOKEN = "YOUR_ACTUAL_BLYNK_TOKEN"
```

### Step 2: Run BLE Bridge
```bash
python ble_blynk_bridge.py
```

### Expected Output:
```
Loading Hemoglobin Regression model...
✓ Hemoglobin model loaded!
Loading 5-Type Anemia Classifier...
✓ Classifier loaded! (Extra Trees, Acc: 98.7%)
Scanning for devices...
Found target: XX:XX:XX:XX:XX:XX
Connected: True
Waiting for data...

[BLE] Received: 75.0,98.0,27.3,0.24,0.35,1.01,45000,42000
  ├─ HR: 75.0 BPM | SpO2: 98.0% | Temp: 27.3°C
  ├─ Activity: 0.98g
  └─ PPG: Red=45000 IR=42000
  [ML] Predicted Hemoglobin: 13.5 g/dL
  [ML] Status: Healthy (Hb=13.5)
  [BLYNK] HR -> 75.0 (Success)
  [BLYNK] SpO2 -> 98.0 (Success)
  [BLYNK] Hemoglobin -> 13.5 g/dL (Success)
```

### Step 3: View in Blynk App
1. Open Blynk mobile app or web dashboard
2. Select your device
3. See live data streaming

---

## Option 2: Use Web App Bridge (No Blynk Needed)

If you don't want to use Blynk, use the web app bridge:

### Step 1: Run Web App Bridge
```bash
python ble_bridge_webapp.py
```

This will:
- Connect to ESP32 via BLE
- Run ML predictions
- Save data to `latest_sensor_data.json`

### Step 2: Check Output File
```bash
type latest_sensor_data.json
```

Should show:
```json
{
  "timestamp": "2024-02-11T10:30:45",
  "connected": true,
  "sensor_data": {
    "heartRate": 75.0,
    "spO2": 98.0,
    "temperature": 27.3,
    "redIntensity": 45000,
    "irIntensity": 42000
  },
  "predictions": {
    "hemoglobin": 13.5,
    "anemiaType": "Healthy / Normal",
    "confidence": 100.0
  }
}
```

### Step 3: View in Web App
```bash
npm run dev
```

Open http://localhost:3000 and manually enter the values from the JSON file.

---

## Option 3: Full System with API Server

For the most complete setup:

### Terminal 1: BLE Bridge
```bash
python ble_bridge_webapp.py
```

### Terminal 2: ML API Server
```bash
python ml_api_server.py
```

### Terminal 3: Web App
```bash
npm run dev
```

---

## Troubleshooting BLE Scanner

If the scanner doesn't find ESP32 immediately:

### Solution 1: Increase Timeout
The scripts now scan for 20-30 seconds instead of 10.

### Solution 2: Reset ESP32
1. Press RESET button on ESP32
2. Wait 5 seconds
3. Run Python script again

### Solution 3: Check ESP32 Status
```bash
python check_esp32_status.py
```

This will scan for 30 seconds and show all ESP32 devices.

### Solution 4: Manual Connection
If you know the MAC address, you can connect directly:

```python
# In ble_bridge_webapp.py, replace the scanning part with:
found_target = "D4:E9:F4:EE:7F:1E"  # Your ESP32 MAC address
```

---

## Quick Commands Reference

### Check if ESP32 is advertising
```bash
python check_esp32_status.py
```

### Run with Blynk
```bash
python ble_blynk_bridge.py
```

### Run for Web App
```bash
python ble_bridge_webapp.py
```

### Start Web App
```bash
npm run dev
```

### Check sensor data file
```bash
type latest_sensor_data.json
```

---

## Data Flow Diagram

### Current Working Setup (Blynk):
```
ESP32 → BLE → ble_blynk_bridge.py → ML Models → Blynk Cloud
                                              ↓
                                         Predictions
                                              ↓
                                      Blynk Mobile App
```

### Alternative Setup (Web App):
```
ESP32 → BLE → ble_bridge_webapp.py → ML Models → latest_sensor_data.json
                                              ↓
                                         Predictions
                                              ↓
                                      React Web App (manual refresh)
```

### Future Setup (Real-time):
```
ESP32 → BLE → ble_bridge_webapp.py → ML Models → WebSocket Server
                                              ↓
                                         Predictions
                                              ↓
                                      React Web App (live updates)
```

---

## Next Steps

1. **Choose your setup:**
   - Blynk (mobile app) → Use `ble_blynk_bridge.py`
   - Web app (browser) → Use `ble_bridge_webapp.py`
   - Both → Run both scripts

2. **Verify data flow:**
   - Check ESP32 Serial Monitor
   - Check Python terminal output
   - Check Blynk app or JSON file

3. **View in web app:**
   - Start web app: `npm run dev`
   - Go to Diagnostic Lab
   - Enter sensor values manually
   - See ML predictions

4. **Optional: Add real-time updates:**
   - Implement WebSocket server
   - Connect React app to WebSocket
   - Get live data streaming

---

## Success Checklist

- [x] ESP32 powered on and running
- [x] `ble_blynk_bridge.py` connects successfully
- [x] ML models loaded
- [ ] Predictions showing in terminal
- [ ] Data visible in Blynk app (if using Blynk)
- [ ] JSON file updating (if using web app bridge)
- [ ] Web app displaying data

---

## Tips

1. **BLE Scanner Issues:** If scanner doesn't find ESP32, press RESET on ESP32 and try again
2. **Stable Readings:** Place finger firmly on MAX30100 for 10 seconds
3. **Multiple Scripts:** You can run both bridges simultaneously if needed
4. **Debugging:** Check Arduino Serial Monitor for BLE transmission logs
5. **Distance:** Keep ESP32 within 5 meters of computer

---

**You're almost there! The hardware is working, BLE is connecting, and ML models are ready. Just need to get the data flowing to the web app!** 🚀
