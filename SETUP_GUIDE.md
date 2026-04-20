# HemaPulse AI - Complete Setup Guide

## Table of Contents
1. [Hardware Setup](#hardware-setup)
2. [Arduino Setup](#arduino-setup)
3. [Python Environment Setup](#python-environment-setup)
4. [Web Application Setup](#web-application-setup)
5. [Running the System](#running-the-system)
6. [Troubleshooting](#troubleshooting)

---

## Hardware Setup

### Required Components
- ESP32-S3 Development Board
- MAX30100 Pulse Oximeter Sensor
- MPU6050 Accelerometer/Gyroscope
- DHT11 Temperature Sensor
- SSD1306 OLED Display (128x64, I2C)
- Breadboard and jumper wires
- USB cable for programming

### Wiring Diagram

```
ESP32-S3          MAX30100
---------         --------
GPIO 21 (SDA) --> SDA
GPIO 22 (SCL) --> SCL
3.3V          --> VCC
GND           --> GND

ESP32-S3          MPU6050
---------         -------
GPIO 21 (SDA) --> SDA (shared I2C bus)
GPIO 22 (SCL) --> SCL (shared I2C bus)
3.3V          --> VCC
GND           --> GND

ESP32-S3          DHT11
---------         -----
GPIO 15       --> DATA
3.3V          --> VCC
GND           --> GND

ESP32-S3          OLED (SSD1306)
---------         --------------
GPIO 21 (SDA) --> SDA (shared I2C bus)
GPIO 22 (SCL) --> SCL (shared I2C bus)
3.3V          --> VCC
GND           --> GND
```

**Important Notes:**
- MAX30100, MPU6050, and OLED share the same I2C bus
- Use 3.3V power (NOT 5V) for all sensors
- Add 4.7kΩ pull-up resistors on SDA and SCL lines if needed

---

## Arduino Setup

### 1. Install Arduino IDE
Download from: https://www.arduino.cc/en/software

### 2. Install ESP32 Board Support
1. Open Arduino IDE
2. Go to **File → Preferences**
3. Add to "Additional Board Manager URLs":
   ```
   https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
   ```
4. Go to **Tools → Board → Boards Manager**
5. Search for "ESP32" and install "esp32 by Espressif Systems"

### 3. Install Required Libraries
Go to **Sketch → Include Library → Manage Libraries** and install:
- **Blynk** (v1.3.2)
- **DHT sensor library** by Adafruit
- **MAX30100lib** by OXullo Intersecans
- **Adafruit GFX Library**
- **Adafruit SSD1306**
- **MPU6050** by Electronic Cats

### 4. Configure Board Settings
1. Go to **Tools → Board** and select "ESP32 Dev Module"
2. **Tools → Partition Scheme** → "Huge APP (3MB No OTA/1MB SPIFFS)"
3. **Tools → Upload Speed** → 115200
4. **Tools → Port** → Select your ESP32 COM port

### 5. Configure Blynk
1. Create account at https://blynk.cloud
2. Create new template:
   - Template ID: Copy this
   - Template Name: "health monitor"
3. Add Virtual Pins:
   - V0: Heart Rate (Integer)
   - V1: SpO2 (Integer)
   - V2: Temperature (Double)
   - V3-V5: Accelerometer X, Y, Z (Double)
   - V6: Hemoglobin (Double)
   - V7: Anemia Type (Integer)
   - V8: User Age (Integer, input)
   - V9: User Gender (Integer, input)
4. Get Auth Token from device settings

### 6. Update Arduino Code
Open `blynk_integration_v2.ino` and update:
```cpp
char auth[] = "YOUR_BLYNK_AUTH_TOKEN_HERE";
```

### 7. Upload Code
1. Connect ESP32 via USB
2. Click **Upload** button
3. Wait for "Done uploading" message
4. Open **Serial Monitor** (115200 baud) to verify

---

## Python Environment Setup

### 1. Install Python
Download Python 3.9+ from: https://www.python.org/downloads/

### 2. Create Virtual Environment (Recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Verify ML Models
Check that these files exist in `ml_training/`:
- `hemoglobin_model.pkl`
- `hemoglobin_metadata.pkl`
- `anemia_5types_model.pkl`
- `anemia_5types_metadata.pkl`

If missing, train the models:
```bash
cd ml_training
python train_hemoglobin_v3.py
python train_5type_classifier_v3.py
cd ..
```

### 5. Configure BLE Bridge
Open `ble_blynk_bridge.py` and update:

**Line 13 - Blynk Auth Token:**
```python
BLYNK_AUTH_TOKEN = "YOUR_BLYNK_AUTH_TOKEN"
```

**Lines 16-18 - Model Paths (if needed):**
```python
HB_MODEL_PATH = "ml_training/hemoglobin_model.pkl"
CLASSIFIER_MODEL_PATH = "ml_training/anemia_5types_model.pkl"
CLASSIFIER_METADATA_PATH = "ml_training/anemia_5types_metadata.pkl"
```

**Lines 24-25 - User Profile:**
```python
USER_AGE = 25
USER_GENDER = 1  # 1 = Male, 0 = Female
```

---

## Web Application Setup

### 1. Install Node.js
Download from: https://nodejs.org/ (LTS version recommended)

### 2. Install Dependencies
```bash
npm install
```

### 3. Configure Environment
Create `.env.local` file:
```env
API_KEY=your_google_gemini_api_key
```

Get API key from: https://makersuite.google.com/app/apikey

### 4. Start Development Server
```bash
npm run dev
```

The app will be available at: http://localhost:3000

### 5. Build for Production (Optional)
```bash
npm run build
npm run preview
```

---

## Running the System

### Complete System Startup Sequence

#### 1. Start Hardware
1. Power on ESP32 (via USB or battery)
2. Wait for OLED to show "READY! Open Blynk"
3. Place finger on MAX30100 sensor
4. Verify readings on OLED display

#### 2. Start BLE Bridge (Terminal 1)
```bash
# Activate virtual environment
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux

# Run BLE bridge
python ble_blynk_bridge.py
```

**Expected Output:**
```
Loading Hemoglobin Regression model...
✓ Hemoglobin model loaded!
Loading 5-Type Anemia Classifier...
✓ Classifier loaded! (Gradient Boosting, Acc: 98.7%)
Scanning for devices...
Found target: XX:XX:XX:XX:XX:XX
Connected: True
Waiting for data...
```

#### 3. Start ML API Server (Terminal 2)
```bash
# Activate virtual environment
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux

# Run API server
python ml_api_server.py
```

**Expected Output:**
```
HemaPulse AI - ML Prediction API Server
Starting server on http://localhost:5000
```

#### 4. Start Web Application (Terminal 3)
```bash
npm run dev
```

**Expected Output:**
```
VITE v6.4.1  ready in 492 ms
➜  Local:   http://localhost:3000/
```

#### 5. Open Blynk App (Mobile/Web)
1. Open Blynk app or web dashboard
2. Select "health monitor" device
3. Verify live data streaming

### Data Flow Verification

1. **ESP32 → BLE Bridge:**
   - Check Terminal 1 for "[BLE] Received: ..." messages
   - Should show HR, SpO2, Temp, Accel data

2. **BLE Bridge → ML Models:**
   - Check Terminal 1 for "[ML] Predicted Hemoglobin: ..." messages
   - Should show anemia type classification

3. **BLE Bridge → Blynk:**
   - Check Terminal 1 for "[BLYNK] HR -> ... (Success)" messages
   - Verify data appears in Blynk app

4. **Web App → API Server:**
   - Open http://localhost:3000
   - Navigate to "Diagnostic Lab"
   - Enter values and click "Run Diagnostic Engine"
   - Check Terminal 2 for API requests

---

## Troubleshooting

### Hardware Issues

**Problem: OLED shows "MAX30100 FAILED"**
- Check I2C connections (SDA, SCL)
- Verify 3.3V power supply
- Try different I2C address (0x57 or 0x5F)
- Test with I2C scanner sketch

**Problem: No heart rate detected**
- Ensure finger is placed correctly on sensor
- Clean sensor surface
- Adjust LED current in code (MAX30100_LED_CURR_50MA)
- Try different finger or hand position

**Problem: Temperature reads 0 or NaN**
- Check DHT11 connections
- Verify GPIO 15 is correct
- Replace DHT11 sensor if faulty
- Add 10kΩ pull-up resistor on data line

### BLE Bridge Issues

**Problem: "Device 'ESP32-HEALTH' NOT FOUND"**
- Ensure ESP32 is powered on
- Check Bluetooth is enabled on computer
- Verify device name in Arduino code matches
- Try scanning manually: `python -m bleak.discover`

**Problem: "Failed to load Hemoglobin model"**
- Check model file paths in `ble_blynk_bridge.py`
- Verify models exist in `ml_training/` folder
- Retrain models if corrupted
- Check file permissions

**Problem: BLE connection drops frequently**
- Reduce distance between ESP32 and computer
- Remove interference sources (WiFi routers, microwaves)
- Update ESP32 firmware
- Increase BLE connection interval in code

### Web Application Issues

**Problem: "Failed to call the Gemini API"**
- Verify API key in `.env.local`
- Check internet connection
- Verify API quota not exceeded
- Try regenerating API key

**Problem: Charts not displaying**
- Check browser console for errors
- Verify recharts library installed
- Clear browser cache
- Try different browser

**Problem: "Cannot connect to API server"**
- Verify `ml_api_server.py` is running
- Check port 5000 is not blocked
- Test API: `curl http://localhost:5000/health`
- Check CORS settings

### Blynk Issues

**Problem: "Blynk: Wait" on OLED**
- Verify Auth Token is correct
- Check internet connection
- Verify Blynk template is active
- Try reconnecting ESP32

**Problem: No data in Blynk app**
- Check virtual pin assignments
- Verify datastreams are configured
- Check device is online in Blynk console
- Review BLE bridge logs for "[BLYNK] Error"

### ML Model Issues

**Problem: Unrealistic predictions**
- Verify input data is in correct units
- Check feature scaling matches training
- Retrain models with updated data
- Validate sensor calibration

**Problem: Low accuracy**
- Collect more training data
- Adjust model hyperparameters
- Add more engineered features
- Try different algorithms

---

## Performance Optimization

### ESP32 Optimization
- Reduce OLED update frequency
- Optimize BLE packet size
- Use deep sleep when idle
- Disable unused peripherals

### Python Optimization
- Use compiled models (joblib)
- Batch predictions when possible
- Implement caching for repeated queries
- Profile code with cProfile

### Web App Optimization
- Enable production build
- Implement lazy loading
- Use React.memo for components
- Optimize chart rendering

---

## Maintenance

### Regular Tasks
- **Daily:** Check sensor readings accuracy
- **Weekly:** Clean sensors, verify connections
- **Monthly:** Update firmware, retrain models
- **Quarterly:** Replace sensors if degraded

### Backup
- Export Blynk data regularly
- Save ML model versions
- Backup user profiles
- Document configuration changes

---

## Support

### Resources
- **Hardware:** ESP32 forums, sensor datasheets
- **ML:** scikit-learn documentation
- **Web:** React, TypeScript docs
- **Cloud:** Blynk documentation

### Contact
For issues or questions, refer to:
- GitHub Issues (if applicable)
- Project documentation
- Community forums

---

**Version:** 1.0.0  
**Last Updated:** 2024  
**License:** Educational/Research Use Only
