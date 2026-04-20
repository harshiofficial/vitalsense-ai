# 🚀 Start Data Collection - Quick Guide

## Current Status
✅ Script ready: `collect_user1.py`
✅ User info configured: Hb=12.0 g/dL, Age=52, Gender=Male, Name=user1
❌ ESP32 not detected

---

## Before Running Collection

### 1. Check ESP32 Connection

**Power On:**
- Plug ESP32 into USB port
- Blue LED should light up

**Check OLED Display:**
- Should show "READY v3!" or similar
- Should show "BLE: Ready"
- Should show sensor readings

**Arduino Serial Monitor:**
```
Open Arduino IDE → Tools → Serial Monitor (115200 baud)
Should see:
  BLE Device Started
  Waiting for connection...
  HR: 0, SpO2: 0%, Temp: 0.0°C
```

### 2. Verify BLE is Working

Run quick test:
```bash
python check_esp32_status.py
```

Expected output:
```
✓ Found ESP32-HEALTH at D4:E9:F4:EE:7F:1E
✓ Device is advertising
```

If not found:
- Press RESET button on ESP32
- Wait 5 seconds
- Try again

---

## Running Data Collection

### Step 1: Prepare
1. ✅ ESP32 powered on and detected
2. ✅ Finger ready to place on sensor
3. ✅ Terminal open in project folder

### Step 2: Run Script
```bash
python collect_user1.py
```

### Step 3: Place Finger
When you see:
```
Please place finger on sensor and keep it steady!
[BLE] Scanning for device...
```

**Immediately place finger on sensor:**
- Firm but gentle pressure
- Cover the sensor completely
- Keep still for 30 seconds

### Step 4: Watch Progress
```
[1/30] HR:72 SpO2:98% Red:45000 IR:42000
[2/30] HR:73 SpO2:98% Red:45100 IR:42100
...
[30/30] HR:72 SpO2:97% Red:45050 IR:42050

✓ Collected 30 samples!
```

### Step 5: Data Saved
```
✓ Saved to: ml_training/user_data_user1_20240211_153022.csv
✓ Created master file: ml_training/collected_training_data.csv

✓ DATA COLLECTION COMPLETE!
```

---

## Troubleshooting

### "Device not found"

**Solution 1: Reset ESP32**
```
1. Press RESET button on ESP32
2. Wait 5 seconds for BLE to initialize
3. Run: python collect_user1.py
```

**Solution 2: Check Arduino Code**
```
1. Open Arduino IDE
2. Open: improved_sensor_accuracy.ino
3. Verify device name: "ESP32-HEALTH"
4. Upload to ESP32
5. Wait for "Done uploading"
6. Run: python collect_user1.py
```

**Solution 3: Increase Scan Timeout**
Edit `collect_user1.py` line 67:
```python
# Change from:
devices = await BleakScanner.discover(timeout=20.0)

# To:
devices = await BleakScanner.discover(timeout=30.0)
```

### "No valid readings"

**Check Sensor Contact:**
- Place finger firmly on sensor
- Ensure good skin contact
- Try different finger
- Clean sensor with soft cloth

**Check Signal Quality:**
- OLED should show Signal Quality > 30%
- Red and IR values should be > 10000
- HR should be 40-200 BPM
- SpO2 should be 70-100%

### "Collection too slow"

**Normal Speed:**
- 30 samples in ~30 seconds
- 1 sample per second

**If slower:**
- Check finger is still on sensor
- Ensure good signal quality
- Keep finger steady

---

## After Collection

### Check Data File
```bash
type ml_training\user_data_user1_*.csv
```

Should show:
```
user_name,actual_hb,age,gender,hr,spo2,temp,raw_red,raw_ir,timestamp
user1,12.0,52,1,72,98,36.5,45000,42000,2024-02-11T15:30:22
user1,12.0,52,1,73,98,36.5,45100,42100,2024-02-11T15:30:23
...
```

### Next Steps

**Option 1: Collect from More People**
```bash
# Create script for user2
# Edit: actual_hb, age, gender, name
python collect_user2.py
```

**Option 2: Retrain with Current Data**
```bash
# If you have data from 3+ people
python retrain_model.py
```

---

## Quick Commands

```bash
# Check ESP32
python check_esp32_status.py

# Collect data
python collect_user1.py

# View collected data
type ml_training\collected_training_data.csv

# Retrain model (after collecting from 3+ people)
python retrain_model.py
```

---

## Expected Timeline

- **ESP32 Setup:** 2 minutes
- **Data Collection:** 30 seconds
- **Verification:** 30 seconds
- **Total:** ~3 minutes per person

---

## Ready Checklist

Before running `collect_user1.py`:

- [ ] ESP32 powered on
- [ ] OLED shows "READY"
- [ ] BLE is advertising
- [ ] Sensor is clean
- [ ] Finger ready
- [ ] Terminal open

**When all checked, run:** `python collect_user1.py`

---

## Need Help?

### Check Connection
```bash
python check_esp32_status.py
```

### Test BLE Bridge
```bash
python ble_blynk_bridge.py
```

### View Arduino Output
```
Arduino IDE → Tools → Serial Monitor (115200 baud)
```

---

**Let's collect that training data! 🎯**
