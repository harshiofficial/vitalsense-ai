================================================================================
  VITALSENSE AI — FLOW TO IMPLEMENT THE CODE
  Step-by-Step Run Instructions
================================================================================

PROJECT: VitalSense AI - Anemia Diagnostic Suite
PURPOSE: This guide explains how to set up and run the complete system.

================================================================================
  PREREQUISITES
================================================================================

Software Required:
  1. Python 3.9 or higher       → https://www.python.org/downloads/
  2. Node.js 18 or higher       → https://nodejs.org/
  3. Arduino IDE 2.x            → https://www.arduino.cc/en/software
  4. Git (optional)             → https://git-scm.com/

Hardware Required:
  - ESP32 Dev Board (ESP32-S3 recommended)
  - MAX30100 PPG Sensor (Heart Rate + SpO2)
  - MPU6050 Accelerometer
  - DHT11 Temperature Sensor
  - SSD1306 OLED Display (128x64)
  - USB Cable (for flashing ESP32)
  - Computer with Bluetooth

================================================================================
  STEP 1: INSTALL PYTHON DEPENDENCIES
================================================================================

Open a terminal/command prompt and run:

  pip install websockets bleak scikit-learn joblib numpy

Expected output:
  Successfully installed websockets bleak scikit-learn joblib numpy

Verify installation:
  python -c "import websockets, bleak, sklearn, joblib, numpy; print('All OK')"

================================================================================
  STEP 2: INSTALL NODE.JS DEPENDENCIES
================================================================================

Navigate to the project folder and run:

  npm install

Expected output:
  added 300+ packages in 30s

================================================================================
  STEP 3: CONFIGURE API KEY
================================================================================

Create a file named .env.local in the project root folder.
Add this line inside it:

  VITE_GEMINI_API_KEY=AIzaSyCpjVLwjHLto3UJSrImIH13795EJmpUIuc

This enables the BloodWise AI assistant and Research Hub features.

================================================================================
  STEP 4: WIRE THE ESP32 HARDWARE
================================================================================

Connect sensors to ESP32 as follows:

  Sensor       | ESP32 Pin | Notes
  -------------|-----------|---------------------------
  MAX30100 SDA | GPIO 21   | I2C Data
  MAX30100 SCL | GPIO 22   | I2C Clock
  MAX30100 VCC | 3.3V      |
  MAX30100 GND | GND       |
  MPU6050 SDA  | GPIO 21   | Same I2C bus
  MPU6050 SCL  | GPIO 22   | Same I2C bus
  MPU6050 VCC  | 3.3V      |
  MPU6050 GND  | GND       |
  SSD1306 SDA  | GPIO 21   | Same I2C bus
  SSD1306 SCL  | GPIO 22   | Same I2C bus
  SSD1306 VCC  | 3.3V      |
  SSD1306 GND  | GND       |
  DHT11 DATA   | GPIO 15   |
  DHT11 VCC    | 3.3V      |
  DHT11 GND    | GND       |

I2C Addresses:
  MAX30100 → 0x57
  MPU6050  → 0x68
  SSD1306  → 0x3C

================================================================================
  STEP 5: FLASH ESP32 FIRMWARE
================================================================================

1. Open Arduino IDE
2. Go to File → Open → select improved_sensor_accuracy.ino
3. Install required libraries via Tools → Manage Libraries:
     - MAX30100lib
     - Adafruit SSD1306
     - Adafruit GFX Library
     - DHT sensor library by Adafruit
     - MPU6050 by Electronic Cats
     - ESP32 BLE Arduino (built-in with ESP32 board package)
4. Go to Tools → Board → ESP32 Arduino → ESP32 Dev Module
5. Go to Tools → Port → select your COM port (e.g., COM3)
6. Click Upload (→ button)
7. Wait for "Done uploading"

Expected OLED display output after flashing:
  VITALSENSE AI
  READY!
  Place finger...

================================================================================
  STEP 6: TRAIN THE ML MODEL (First Time Only)
================================================================================

Run this command in the project folder:

  python train_improved_model.py

Expected output:
  Training Improved Hemoglobin Model - 50,000 Samples
  Samples  : 50,000
  Features : 42
  Training Gradient Boosting...
    GB  MAE: ±0.881 g/dL   R²: 0.5902
  Training Random Forest...
    RF  MAE: ±0.880 g/dL   R²: 0.5902
  Building Ensemble...
    ENS MAE: ±0.879 g/dL   R²: 0.5924
  Model saved to ml_training/

NOTE: This takes 5-10 minutes. Only needed once.
      Skip this step if ml_training/ folder already has .pkl files.

================================================================================
  STEP 7: START THE WEBSOCKET SERVER
================================================================================

Open Terminal 1 and run:

  python websocket_server.py

Expected output:
  ======================================================================
  VitalSense AI - Real-Time WebSocket Server
  ======================================================================
  Loading ML Models...
  Ensemble models loaded (GB + RF)
  Accuracy: ±0.879 g/dL
  Trained on: 42,500 samples

  [WS] Starting WebSocket server on port 8765...
  [WS] WebSocket server running on ws://localhost:8765

  [BLE] Scanning for 'ESP32-HEALTH'...
  [BLE] Found D4:E9:F4:EE:7F:1E
  [BLE] Connecting...
  [BLE] Connected

KEEP THIS TERMINAL RUNNING.

Troubleshooting:
  - "Bluetooth not available" → Turn on Bluetooth in Windows Settings
  - "Port 8765 in use" → Run: netstat -ano | findstr :8765
                         Then: taskkill /F /PID <pid>
  - "ESP32 not found" → Press RESET button on ESP32, wait 5 seconds

================================================================================
  STEP 8: START THE WEB APPLICATION
================================================================================

Open Terminal 2 and run:

  npm run dev

Expected output:
  VITE v6.4.1  ready in 570 ms
  Local:   http://localhost:3000/
  Network: http://192.168.x.x:3000/

KEEP THIS TERMINAL RUNNING.

================================================================================
  STEP 9: OPEN THE WEB APP IN BROWSER
================================================================================

Open your browser and go to:

  http://localhost:3000

You should see:
  - VitalSense AI dashboard with dark sidebar
  - "Live Monitor" tab selected
  - Connection status indicator (top right)
  - Sensor metrics cards (Heart Rate, SpO2, Temperature)

================================================================================
  STEP 10: SET YOUR USER PROFILE
================================================================================

1. Click the profile button in the top-right corner
2. Enter your details:
     - Age (years)
     - Gender (Male / Female)
     - Weight (kg)
     - Height (cm)
3. BMI is calculated automatically
4. Click "Save Profile"

This personalizes hemoglobin predictions for your body characteristics.

================================================================================
  STEP 11: TAKE A READING
================================================================================

1. Make sure ESP32 is powered on and OLED shows "READY"
2. Place your finger firmly on the MAX30100 sensor
3. Keep your finger still — do not move for 30 seconds
4. Watch the web app:
     - Heart rate updates every 1-2 seconds
     - SpO2 percentage shown
     - Hemoglobin prediction appears (e.g., 14.8 g/dL)
     - Severity status: Normal / Mild / Moderate / Severe

================================================================================
  EXPECTED OUTPUT (Web App)
================================================================================

Dashboard shows:
  HEART RATE:   72 BPM
  BLOOD OXYGEN: 98%
  BODY TEMP:    36.6°C
  HEMOGLOBIN:   14.8 g/dL
  STATUS:       Normal - No anemia detected
  ACTION:       Continue healthy lifestyle

Terminal 1 (WebSocket Server) shows:
  [BLE] 72.5,98.2,36.6,0.01,0.02,0.98,48500,51200
  [ML] Hb: 14.80 g/dL (Age:20, Gender:F, BMI:22.5)
  [SEVERITY] Normal - No anemia detected
  [WS] Broadcasted to 1 client(s)

================================================================================
  EXPLORING OTHER FEATURES
================================================================================

PPG Waveforms tab:
  - Click "PPG Waveforms" in sidebar
  - Shows live Red/IR signal graphs
  - Visualizes pulse waveform in real-time

Diagnostic Lab tab:
  - Click "Diagnostic Lab" in sidebar
  - Manually enter sensor values
  - Get instant hemoglobin prediction

Nutrition AI tab:
  - Click "Nutrition AI" in sidebar
  - Click "Generate Plan"
  - AI creates personalized meal plan based on your Hb level

Research Hub tab:
  - Click "Research Hub" in sidebar
  - Type a medical query (e.g., "iron deficiency treatment 2024")
  - AI searches and summarizes medical research

Model Analysis tab:
  - Click "Insights" in sidebar
  - View feature importance chart
  - See model comparison (GB vs RF vs others)
  - Confusion matrix visualization

BloodWise AI (Chat):
  - Click "Ask BloodWise AI" button in sidebar
  - Ask medical questions about anemia
  - Get AI-powered answers

================================================================================
  SHUTDOWN PROCEDURE
================================================================================

1. Stop Web App:     Press Ctrl+C in Terminal 2
2. Stop WS Server:   Press Ctrl+C in Terminal 1
3. Unplug ESP32:     Remove USB cable

================================================================================
  TROUBLESHOOTING QUICK REFERENCE
================================================================================

Problem                        | Solution
-------------------------------|------------------------------------------
Bluetooth not available        | Enable in Windows Settings → Bluetooth
ESP32 not found by server      | Press RESET on ESP32, restart server
Port 8765 already in use       | taskkill /F /PID <pid from netstat>
Port 3000 already in use       | npm run dev uses next available port
No sensor data in app          | Place finger firmly, keep still 30s
Shows anemia for healthy person| Set correct user profile (age/gender/weight)
Web app shows wrong interface  | Run npm run dev from project ROOT folder
Server crashes on startup      | Check Python version: python --version (3.9+)
npm install fails              | Check Node version: node --version (18+)

================================================================================
  END OF FLOW GUIDE
================================================================================
