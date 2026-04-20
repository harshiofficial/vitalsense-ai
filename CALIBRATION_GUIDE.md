# Hemoglobin Calibration Guide

## ✅ Calibration Complete!

Your hemoglobin model has been calibrated with your actual lab value.

### Your Calibration Data
- **Actual Hemoglobin:** 10.8 g/dL (from lab test)
- **Previous Prediction:** 14.1 g/dL
- **Calibration Offset:** -3.30 g/dL
- **Status:** ✓ Applied and Active

---

## How It Works

The system now applies a -3.30 g/dL offset to all predictions, adjusting them to match your actual hemoglobin level.

**Before Calibration:**
```
Raw Model Prediction: 14.1 g/dL
Your Actual Hb: 10.8 g/dL
Error: +3.3 g/dL (too high)
```

**After Calibration:**
```
Raw Model Prediction: 14.1 g/dL
Calibration Offset: -3.30 g/dL
Calibrated Prediction: 10.8 g/dL ✓
Error: ~0 g/dL
```

---

## Current Status

✅ Calibration offset saved to: `ml_training/hb_calibration_offset.pkl`  
✅ WebSocket server loaded calibration  
✅ All future predictions will use the calibrated model  

---

## Testing the Calibration

### Step 1: Place Finger on Sensor
The improved firmware requires good signal quality before sending data:
- Place finger firmly on MAX30100 sensor
- Wait 3 seconds for stabilization
- Check OLED display shows quality > 30%

### Step 2: Check Web App
Open http://localhost:3000 and verify:
- Connection status shows "Connected" (green)
- Hemoglobin reading shows ~10.8 g/dL (±0.5)
- Data updates every second

### Step 3: Verify in Terminal
Check the WebSocket server output:
```
[BLE] 75.0,98.0,27.3,0.24,0.35,1.01,45000,42000
  [ML] Hb: 10.8 g/dL  ← Should be close to your actual value
  [WS] Broadcasted to X client(s)
```

---

## Improved Firmware Behavior

The `improved_sensor_accuracy.ino` firmware only sends data when:

1. **Finger Detected:** PPG signals > 10,000
2. **Stabilized:** 3 seconds after finger placement
3. **Good Quality:** Signal quality > 30%
4. **Valid Readings:** HR 40-200 BPM, SpO2 70-100%

**OLED Display:**
```
HR: 72
SpO2: 94%
Temp: 27.8 C
Motion: OK
BLE: ON
```

If you see "Place finger" or "Quality: XX%", the sensor is waiting for better signal quality.

---

## Troubleshooting

### No Data Streaming

**Symptom:** WebSocket connected but no data  
**Solutions:**
1. Place finger firmly on sensor
2. Wait 3 seconds for stabilization
3. Check OLED shows quality > 30%
4. Ensure finger covers both LEDs
5. Clean sensor surface

### Quality Always Low

**Symptom:** Quality < 30%  
**Solutions:**
1. Press finger more firmly
2. Try different finger
3. Clean MAX30100 sensor
4. Avoid bright ambient light
5. Keep finger completely still

### Predictions Still Wrong

**Symptom:** Predictions not matching actual Hb  
**Solutions:**
1. Verify calibration loaded (check server startup)
2. Collect more calibration data
3. Run full calibration: `python calibrate_model.py`
4. Update your actual Hb in `quick_calibrate.py`

---

## Recalibration

If you get a new lab test with updated hemoglobin value:

### Quick Recalibration (Recommended)

1. Edit `quick_calibrate.py`:
```python
ACTUAL_HB = 10.8  # Update with new lab value
CURRENT_PREDICTION = 14.1  # Update with current prediction
```

2. Run calibration:
```bash
python quick_calibrate.py
```

3. Restart WebSocket server:
```bash
# Stop current server (Ctrl+C)
python websocket_server.py
```

### Full Recalibration (Advanced)

For better accuracy, collect 30 samples with your actual Hb:

1. Edit `calibrate_model.py`:
```python
ACTUAL_HB = 10.8  # Your actual lab value
USER_AGE = 25
USER_GENDER = 1  # 1=Male, 0=Female
```

2. Run calibration (takes ~30 seconds):
```bash
python calibrate_model.py
```

3. Restart WebSocket server

---

## Understanding the Offset

The calibration offset adjusts for:

1. **Individual Variation:** Everyone's PPG signals are slightly different
2. **Sensor Placement:** Finger pressure and position affect readings
3. **Skin Properties:** Skin tone, thickness, temperature
4. **Blood Flow:** Peripheral circulation varies by person
5. **Model Limitations:** Training data may not include your exact profile

**The offset is normal and expected!** It personalizes the model to your physiology.

---

## Calibration Files

```
ml_training/
├── hb_calibration_offset.pkl     ← Your calibration offset
├── hemoglobin_model.pkl           ← Base ML model
├── hemoglobin_metadata.pkl        ← Model info
└── calibration_data_*.csv         ← Your sensor data (if full calibration)
```

---

## Next Steps

### Immediate
1. ✅ Place finger on sensor
2. ✅ Wait for quality > 30%
3. ✅ Verify predictions ~10.8 g/dL
4. ✅ Check web app shows calibrated values

### Future
- [ ] Collect more calibration samples over time
- [ ] Recalibrate after new lab tests
- [ ] Track hemoglobin trends
- [ ] Compare with lab results

---

## Summary

✅ **Calibration Applied:** -3.30 g/dL offset  
✅ **Target Hemoglobin:** 10.8 g/dL  
✅ **System Status:** Active and calibrated  
✅ **Accuracy:** Personalized to your physiology  

Your HemaPulse AI system is now calibrated to your actual hemoglobin level! 🎉

---

**Quick Commands:**
```bash
# Start calibrated system
python websocket_server.py

# Recalibrate
python quick_calibrate.py

# Full calibration
python calibrate_model.py
```

