# 🚀 VitalSense AI - Complete Startup Guide

## Quick Start (3 Steps)

### Step 1: Start WebSocket Server (Terminal 1)
```bash
python websocket_server.py
```

**Expected Output:**
```
======================================================================
VitalSense AI - Real-Time WebSocket Server
======================================================================

Loading ML Models...
✓ Hemoglobin model loaded
  Model: GradientBoosting_Enhanced
  Accuracy: ±0.81 g/dL
  Trained on: 6,800 samples
  Works for all users - no calibration needed!
✓ Severity classifier loaded (WHO-based)

[WS] Starting WebSocket server on port 8765...
[WS] ✓ WebSocket server running on ws://localhost:8765

Waiting for ESP32 and web clients...
```

**Keep this terminal running!**

---

### Step 2: Start Web App (Terminal 2)
```bash
npm run dev
```

**Expected Output:**
```
> hemapulse-ai-anemia-diagnostic-suite@0.0.0 dev
> vite

  VITE v6.4.1  ready in 539 ms

  ➜  Local:   http://localhost:3000/
  ➜  Network: http://192.168.x.x:3000/
  ➜  press h + enter to show help
```

**Keep this terminal running!**

---

### Step 3: Connect ESP32 (Hardware)

1. **Power On ESP32**
   - Plug ESP32 into USB port
   - Blue LED should light up

2. **Check OLED Display**
   - Should show "READY v3!" or similar
   - Should show "BLE: Ready"
   - Should show sensor readings

3. **Verify BLE is Broadcasting**
   - Device name: "ESP32-HEALTH"
   - Should be discoverable

**If ESP32 not working, see troubleshooting below**

---

### Step 4: Open Web App

Open browser and go to:
```
http://localhost:3000
```

You should see:
- ✅ VitalSense AI interface
- ✅ Dark sidebar with red logo
- ✅ User profile button (top-right)
- ✅ Dashboard with sensor data
- ✅ Connection status indicator

---

## Complete System Check

### Terminal 1: WebSocket Server Status

**Check if running:**
```bash
netstat -ano | findstr ":8765"
```

**Should show:**
```
TCP    0.0.0.0:8765    0.0.0.0:0    LISTENING    [PID]
```

**If not running, start it:**
```bash
python websocket_server.py
```

---

### Terminal 2: Web App Status

**Check if running:**
```bash
netstat -ano | findstr ":3000"
```

**Should show:**
```
TCP    0.0.0.0:3000    0.0.0.0:0    LISTENING    [PID]
```

**If not running, start it:**
```bash
npm run dev
```

---

### ESP32 Connection Check

**Quick test:**
```bash
python check_esp32_status.py
```

**Expected output:**
```
✓ Found ESP32-HEALTH at D4:E9:F4:EE:7F:1E
✓ Device is advertising
```

**If not found:**
1. Press RESET button on ESP32
2. Wait 5 seconds
3. Run test again

---

## Troubleshooting

### Problem: WebSocket Server Won't Start

**Error: "Address already in use"**

**Solution:**
```bash
# Find process using port 8765
netstat -ano | findstr ":8765"

# Kill the process (replace [PID] with actual PID)
taskkill /F /PID [PID]

# Start server again
python websocket_server.py
```

---

### Problem: Web App Won't Start

**Error: "Port 3000 already in use"**

**Solution:**
```bash
# Find process using port 3000
netstat -ano | findstr ":3000"

# Kill the process (replace [PID] with actual PID)
taskkill /F /PID [PID]

# Start app again
npm run dev
```

---

### Problem: ESP32 Not Found

**Symptoms:**
- WebSocket server shows "Device not found"
- Web app shows "Disconnected"

**Solutions:**

**1. Check USB Connection**
```bash
# Check if ESP32 is connected
mode
```

**2. Reset ESP32**
- Press RESET button on ESP32
- Wait 5 seconds
- Check OLED display

**3. Upload Arduino Code**
```bash
# Open Arduino IDE
# File → Open → improved_sensor_accuracy.ino
# Tools → Board → ESP32 Dev Module
# Tools → Port → Select COM port
# Upload
```

**4. Check BLE**
```bash
python check_esp32_status.py
```

**5. Test BLE Bridge**
```bash
python ble_blynk_bridge.py
```

---

### Problem: Web App Shows Wrong App

**Symptoms:**
- Shows "Healthist" instead of "VitalSense AI"
- Wrong interface

**Solution:**
```bash
# Make sure you're in the ROOT directory
cd C:\Users\Harshita sree\Downloads\hemapulse-ai-anemia-diagnostic-suite

# NOT in health-app subdirectory!
# Start from root:
npm run dev
```

---

### Problem: No Sensor Data

**Symptoms:**
- Web app shows "Disconnected"
- No real-time updates

**Check:**

**1. WebSocket Server Running?**
```bash
netstat -ano | findstr ":8765"
```

**2. ESP32 Connected?**
```bash
python check_esp32_status.py
```

**3. Browser Console Errors?**
- Open browser DevTools (F12)
- Check Console tab for errors
- Check Network tab for WebSocket connection

**4. Restart Everything:**
```bash
# Terminal 1: Stop and restart WebSocket server
Ctrl+C
python websocket_server.py

# Terminal 2: Stop and restart web app
Ctrl+C
npm run dev

# Hardware: Reset ESP32
Press RESET button
```

---

## Using the System

### 1. Set Your Profile

1. Click profile button (top-right corner)
2. Enter your details:
   - Age (years)
   - Gender (Male/Female)
   - Weight (kg)
   - Height (cm)
3. Click "Save Profile"

**Your profile is saved locally and used for personalized predictions!**

---

### 2. Take a Reading

1. Place finger on MAX30102 sensor
2. Keep finger still and steady
3. Wait for readings to stabilize (~30 seconds)
4. View results:
   - Hemoglobin level
   - Severity classification
   - Recommendations

---

### 3. View Different Tabs

- **Dashboard**: Real-time sensor data and health metrics
- **Signals**: PPG waveforms and signal analysis
- **Nutrition**: AI-powered nutrition recommendations
- **Lab**: Hemoglobin prediction tool
- **Analysis**: Model performance and accuracy
- **Research**: Medical research and information

---

## Daily Startup Routine

### Morning Setup (5 minutes)

**1. Open Project Folder**
```bash
cd C:\Users\Harshita sree\Downloads\hemapulse-ai-anemia-diagnostic-suite
```

**2. Start WebSocket Server (Terminal 1)**
```bash
python websocket_server.py
```
Wait for "✓ WebSocket server running"

**3. Start Web App (Terminal 2)**
```bash
npm run dev
```
Wait for "ready in XXX ms"

**4. Power On ESP32**
- Plug into USB
- Check OLED shows "READY"

**5. Open Browser**
```
http://localhost:3000
```

**6. Set Your Profile**
- Click profile button
- Enter/verify your details
- Save

**7. Ready to Use!**
- Place finger on sensor
- Get readings

---

## Shutdown Routine

### End of Day (1 minute)

**1. Stop Web App (Terminal 2)**
```bash
Ctrl+C
```

**2. Stop WebSocket Server (Terminal 1)**
```bash
Ctrl+C
```

**3. Unplug ESP32**
- Remove USB cable
- Store safely

**4. Close Browser**

---

## System Requirements

### Software:
- ✅ Python 3.8+ (installed)
- ✅ Node.js 16+ (installed)
- ✅ npm (installed)
- ✅ Arduino IDE (for ESP32 programming)

### Hardware:
- ✅ ESP32 Dev Board
- ✅ MAX30102 Sensor
- ✅ USB Cable
- ✅ Computer with Bluetooth

### Ports Used:
- 8765: WebSocket Server
- 3000: Web App
- BLE: ESP32 Communication

---

## Quick Commands Reference

### Check What's Running
```bash
# Check WebSocket server
netstat -ano | findstr ":8765"

# Check web app
netstat -ano | findstr ":3000"

# Check ESP32
python check_esp32_status.py
```

### Start Services
```bash
# WebSocket server
python websocket_server.py

# Web app
npm run dev
```

### Stop Services
```bash
# In each terminal
Ctrl+C

# Or kill by PID
taskkill /F /PID [PID]
```

### Test ESP32
```bash
# Quick status check
python check_esp32_status.py

# Full BLE test
python ble_blynk_bridge.py
```

---

## Support Files

### Documentation:
- `START_GUIDE.md` - This file
- `USER_PROFILE_GUIDE.md` - User profile system
- `FINAL_SOLUTION_SUMMARY.md` - Complete solution overview
- `SCALABILITY_PROOF.md` - Multi-user testing results

### Scripts:
- `websocket_server.py` - Main server
- `check_esp32_status.py` - ESP32 diagnostics
- `ble_blynk_bridge.py` - BLE testing

### Arduino:
- `improved_sensor_accuracy.ino` - ESP32 firmware

---

## Success Checklist

Before using the system, verify:

- [ ] WebSocket server running (Terminal 1)
- [ ] Web app running (Terminal 2)
- [ ] ESP32 powered on
- [ ] OLED shows "READY"
- [ ] Browser open to localhost:3000
- [ ] VitalSense AI interface visible
- [ ] User profile set
- [ ] Connection status shows "Connected" or "Optimal"

**When all checked, you're ready to use VitalSense AI!** ✅

---

## Getting Help

### Check Logs:

**WebSocket Server:**
- Look at Terminal 1 output
- Shows BLE connection status
- Shows prediction results

**Web App:**
- Look at Terminal 2 output
- Shows compilation errors
- Shows hot reload status

**Browser Console:**
- Press F12 in browser
- Check Console tab
- Check Network tab

### Common Issues:

1. **"Device not found"** → Reset ESP32
2. **"Port already in use"** → Kill old process
3. **"Wrong app showing"** → Run from root directory
4. **"No sensor data"** → Check all 3 components running

---

## Summary

**3 Simple Steps:**
1. `python websocket_server.py` (Terminal 1)
2. `npm run dev` (Terminal 2)
3. Power on ESP32 + Open http://localhost:3000

**That's it! VitalSense AI is ready to use!** 🎉
