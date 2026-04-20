# VitalSense AI — Anemia Diagnostic Suite

<div align="center">

![VitalSense AI](https://img.shields.io/badge/VitalSense-AI-red?style=for-the-badge)
![Version](https://img.shields.io/badge/version-2.0.0-blue?style=for-the-badge)
![License](https://img.shields.io/badge/license-Educational-green?style=for-the-badge)

**Real-time hemoglobin prediction and anemia severity classification using wearable PPG sensors, machine learning, and a React web dashboard.**

</div>

---

## ⚠️ Medical Disclaimer

This system is for **research and educational purposes only**. It is not FDA approved. Always consult a qualified healthcare professional for medical decisions.

---

## 🎯 Overview

VitalSense AI connects an ESP32 wearable sensor to a web dashboard via BLE + WebSocket. It predicts hemoglobin levels in real-time using an ensemble ML model (Gradient Boosting + Random Forest) trained on 50,000 clinically-grounded samples — no lab test required.

---

## ✨ Features

- **Live Monitor** — Real-time HR, SpO2, temperature, hemoglobin
- **WHO Severity Classification** — Normal / Mild / Moderate / Severe anemia
- **Multi-User Support** — Personalized predictions using age, gender, weight, height
- **PPG Signal Viewer** — Live waveform visualization
- **Nutrition AI** — Gemini-powered dietary recommendations
- **Research Hub** — AI medical research search (Google Grounding)
- **Model Analysis** — Feature importance, confusion matrix, model comparison
- **BloodWise AI** — In-app AI assistant (Gemini API)

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Hardware | ESP32-S3, MAX30100, MPU6050, DHT11, SSD1306 OLED |
| Firmware | Arduino C++ (BLE only, no Blynk) |
| Backend | Python 3.9+, websockets, bleak, scikit-learn, joblib |
| Frontend | React 19, TypeScript, Vite, Tailwind CSS, Recharts |
| AI | Google Gemini API (`@google/genai`) |

---

## 📁 Project Structure

```
vitalsense-ai/
├── components/
│   ├── Dashboard.tsx          # Live vitals + symptom correlation
│   ├── Layout.tsx             # Sidebar, navigation, BloodWise AI chat
│   ├── UserProfile.tsx        # Age / gender / weight / height modal
│   ├── SignalViewer.tsx       # PPG waveform charts
│   ├── PredictionTool.tsx     # Manual hemoglobin prediction
│   ├── NutritionGuide.tsx     # AI nutrition plans
│   ├── ResearchHub.tsx        # Gemini-powered research search
│   └── ModelAnalysis.tsx      # ML model metrics & charts
├── ml_training/
│   ├── hemoglobin_model.pkl   # Gradient Boosting model
│   ├── hemoglobin_rf_model.pkl# Random Forest model
│   └── hemoglobin_metadata.pkl# Ensemble weights & metrics
├── App.tsx                    # Root component, WebSocket integration
├── index.html                 # Entry HTML (Tailwind CDN, font)
├── index.tsx                  # React entry point
├── types.ts                   # TypeScript interfaces
├── useWebSocket.ts            # WebSocket hook
├── websocket_server.py        # BLE → WebSocket bridge + ML inference
├── severity_classifier.py     # WHO-based anemia severity logic
├── improved_sensor_accuracy.ino # ESP32 firmware (BLE, MAX30100, MPU6050)
├── train_improved_model.py    # Model training script (50k samples)
├── package.json
├── tsconfig.json
├── vite.config.ts
└── .env.local                 # VITE_GEMINI_API_KEY
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Node.js 18+
- Arduino IDE (to flash ESP32)
- Bluetooth enabled on your PC

### 1. Install Python dependencies

```bash
pip install websockets bleak scikit-learn joblib numpy
```

### 2. Install Node dependencies

```bash
npm install
```

### 3. Configure API key

Create `.env.local` in the project root:

```
VITE_GEMINI_API_KEY=your_gemini_api_key_here
```

### 4. Flash ESP32

Open `improved_sensor_accuracy.ino` in Arduino IDE:
- Board: **ESP32 Dev Module**
- Upload speed: **115200**
- Flash and verify OLED shows `VITALSENSE AI READY`

### 5. Run the system

**Terminal 1 — WebSocket server:**
```bash
python websocket_server.py
```

**Terminal 2 — Web app:**
```bash
npm run dev
```

Open browser: **http://localhost:3000**

---

## 🔌 ESP32 Hardware

| Sensor | Purpose | I2C Address |
|--------|---------|-------------|
| MAX30100 | PPG (Red + IR) | 0x57 |
| MPU6050 | Accelerometer | 0x68 |
| DHT11 | Temperature | GPIO 15 |
| SSD1306 | OLED Display | 0x3C |

**BLE Config:**
- Device name: `ESP32-HEALTH`
- Service UUID: `12345678-1234-1234-1234-1234567890ab`
- Characteristic UUID: `abcd1234-5678-1234-5678-abcdef123456`
- Data format: `HR,SpO2,Temp,AccX,AccY,AccZ,Red,IR`

---

## 🧠 ML Model

| Property | Value |
|----------|-------|
| Algorithm | Ensemble (Gradient Boosting + Random Forest) |
| Training samples | 50,000 |
| Features | 42 (PPG signals + demographics + interactions) |
| MAE | ±0.879 g/dL |
| R² Score | 0.5924 |
| Calibration needed | ❌ None |

### WHO Severity Thresholds

| Severity | Male (Hb g/dL) | Female (Hb g/dL) |
|----------|---------------|-----------------|
| Normal | ≥ 13.0 | ≥ 12.0 |
| Mild | 11.0 – 12.9 | 11.0 – 11.9 |
| Moderate | 8.0 – 10.9 | 8.0 – 10.9 |
| Severe | < 8.0 | < 8.0 |

---

## 🔄 Data Flow

```
ESP32 (BLE)
    ↓  HR, SpO2, Temp, AccX/Y/Z, Red, IR  (every 1s)
websocket_server.py
    ↓  ML inference → Hb prediction + severity
WebSocket (ws://localhost:8765)
    ↓  JSON sensor_data message
React App (useWebSocket.ts)
    ↓  State update
Dashboard / PredictionTool / SignalViewer
```

---

## 🐛 Troubleshooting

| Problem | Solution |
|---------|---------|
| Port 8765 already in use | `netstat -ano \| findstr :8765` then `taskkill /F /PID <pid>` |
| ESP32 not found | Turn on Bluetooth, press RESET on ESP32, restart server |
| Wrong app on localhost:3000 | Run `npm run dev` from project root, not `health-app/` |
| Bluetooth not available | Enable Bluetooth in Windows Settings → Bluetooth & devices |
| No sensor data | Place finger firmly on MAX30100, keep still for 30s |
| Anemia shown for healthy person | Set correct user profile (age, gender, weight, height) |

---

## 📊 API — WebSocket Messages

**Server → Client (sensor data):**
```json
{
  "type": "sensor_data",
  "timestamp": "2025-01-01T12:00:00",
  "connected": true,
  "data": {
    "heartRate": 72.5,
    "spO2": 98.2,
    "temperature": 36.6,
    "hemoglobin": 14.8,
    "severity": "Normal",
    "severityLevel": 0,
    "severityColor": "green"
  }
}
```

**Client → Server (user profile):**
```json
{
  "type": "update_user_profile",
  "profile": {
    "age": 25,
    "gender": "F",
    "weight": 59,
    "height": 162
  }
}
```

---

## 🔁 Retrain Model

To retrain with updated data:

```bash
python train_improved_model.py
```

Then restart `websocket_server.py` to load the new model.

---

<div align="center">

**Made with ❤️ for advancing non-invasive anemia detection**

</div>
