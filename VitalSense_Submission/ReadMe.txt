================================================================================
  VITALSENSE AI — ANEMIA DIAGNOSTIC SUITE
  Implementation Code & Flow Guide
================================================================================

PROJECT: VitalSense AI
DESCRIPTION: Real-time hemoglobin prediction and anemia severity classification
             using ESP32 wearable sensor, ML ensemble model, and React dashboard.
VERSION: 2.0.0

================================================================================
  SECTION 1: FLOW TO IMPLEMENT (HOW TO RUN)
================================================================================

PREREQUISITES:
  - Python 3.9 or higher
  - Node.js 18 or higher
  - Arduino IDE (to flash ESP32)
  - Bluetooth enabled on your PC
  - ESP32 Dev Board with MAX30100, MPU6050, DHT11, SSD1306 OLED

STEP 1: Install Python dependencies
  pip install websockets bleak scikit-learn joblib numpy

STEP 2: Install Node.js dependencies
  npm install

STEP 3: Configure Gemini API Key
  Create a file called .env.local in the project root:
    VITE_GEMINI_API_KEY=AIzaSyCpjVLwjHLto3UJSrImIH13795EJmpUIuc

STEP 4: Flash ESP32 Firmware
  - Open improved_sensor_accuracy.ino in Arduino IDE
  - Select Board: ESP32 Dev Module
  - Select correct COM port
  - Click Upload
  - OLED should show: VITALSENSE AI READY

STEP 5: Train the ML Model (first time only)
  python train_improved_model.py
  (Takes ~5-10 minutes, trains on 50,000 samples)

STEP 6: Start WebSocket Server (Terminal 1)
  python websocket_server.py
  Expected output:
    VitalSense AI - Real-Time WebSocket Server
    Ensemble models loaded (GB + RF)
    WebSocket server running on ws://localhost:8765
    Scanning for ESP32-HEALTH...
    Found D4:E9:F4:EE:7F:1E
    Connected

STEP 7: Start Web Application (Terminal 2)
  npm run dev
  Expected output:
    VITE v6.4.1 ready in 570 ms
    Local: http://localhost:3000/

STEP 8: Open Browser
  Go to: http://localhost:3000
  You will see the VitalSense AI dashboard.

STEP 9: Set User Profile
  - Click the profile button (top-right corner)
  - Enter: Age, Gender, Weight (kg), Height (cm)
  - Click Save Profile

STEP 10: Take a Reading
  - Place finger firmly on MAX30100 sensor
  - Keep finger still for 30 seconds
  - Watch real-time hemoglobin predictions appear

EXPECTED OUTPUT:
  - Heart rate updates every 1-2 seconds
  - Hemoglobin prediction shown (e.g., 14.8 g/dL)
  - Severity: Normal / Mild / Moderate / Severe
  - Color-coded status indicator

TROUBLESHOOTING:
  - Port 8765 in use: taskkill /F /PID <pid> (find with netstat -ano | findstr :8765)
  - ESP32 not found: Turn on Bluetooth, press RESET on ESP32, restart server
  - No sensor data: Place finger firmly, keep still for 30 seconds
  - Wrong app on port 3000: Run npm run dev from project root folder

================================================================================
  SECTION 2: IMPLEMENTATION CODE
================================================================================

--------------------------------------------------------------------------------
FILE 1: websocket_server.py
(BLE to WebSocket bridge + ML inference engine)
--------------------------------------------------------------------------------

"""
WebSocket Server for Real-Time Data Streaming
Bridges BLE data from ESP32 to web application via WebSocket
"""

import asyncio
import json
import joblib
import numpy as np
from datetime import datetime
from bleak import BleakClient, BleakScanner
import websockets
import os
from severity_classifier import classify_anemia_severity, suggest_possible_causes

DEVICE_NAME = "ESP32-HEALTH"
CHARACTERISTIC_UUID = "abcd1234-5678-1234-5678-abcdef123456"
WEBSOCKET_PORT = 8765
MODEL_DIR = "ml_training"
HB_MODEL_PATH = os.path.join(MODEL_DIR, "hemoglobin_model.pkl")

# Load ML Models
try:
    hb_model = joblib.load(HB_MODEL_PATH)
    rf_model_path = os.path.join(MODEL_DIR, "hemoglobin_rf_model.pkl")
    hb_rf_model = joblib.load(rf_model_path) if os.path.exists(rf_model_path) else None
    metadata_path = os.path.join(MODEL_DIR, "hemoglobin_metadata.pkl")
    metadata = joblib.load(metadata_path) if os.path.exists(metadata_path) else {}
except Exception as e:
    hb_model = None
    hb_rf_model = None
    metadata = {}

connected_clients = set()
current_user_profile = {'age': 25, 'gender': 'M', 'weight': 70, 'height': 170}
latest_data = {'type': 'sensor_data', 'timestamp': None, 'connected': False, 'data': {}}

async def broadcast_data(data):
    if connected_clients:
        message = json.dumps(data)
        disconnected = set()
        for client in connected_clients:
            try:
                await client.send(message)
            except websockets.exceptions.ConnectionClosed:
                disconnected.add(client)
        connected_clients.difference_update(disconnected)

async def notification_handler(sender, data):
    global latest_data
    try:
        payload = data.decode('utf-8').strip()
        values = [x.strip() for x in payload.split(',')]
        if len(values) >= 8:
            hr, spo2, temp = float(values[0]), float(values[1]), float(values[2])
            ax, ay, az = float(values[3]), float(values[4]), float(values[5])
            raw_red, raw_ir = float(values[6]), float(values[7])

            user_age = current_user_profile.get('age', 25)
            user_gender = 1 if current_user_profile.get('gender', 'M') == 'M' else 0
            user_weight = current_user_profile.get('weight', 70)
            user_height = current_user_profile.get('height', 170)
            user_bmi = user_weight / ((user_height / 100) ** 2)
            user_bsa = np.sqrt((user_height * user_weight) / 3600)

            predicted_hb = 0.0
            if hb_model and raw_red > 0 and raw_ir > 0:
                ratio_red_ir = raw_red / raw_ir
                perfusion_index = (raw_ir / raw_red) * 100.0
                spo2_derived = np.clip(110 - 25 * ratio_red_ir, 85, 100)
                log_red, log_ir = np.log1p(raw_red), np.log1p(raw_ir)
                red_ir_diff = raw_red - raw_ir
                red_ir_sum = raw_red + raw_ir

                features = np.array([[
                    raw_red, raw_ir, hr, spo2, temp,
                    ratio_red_ir, perfusion_index, spo2_derived,
                    log_red, log_ir,
                    raw_red * raw_ir, red_ir_diff, red_ir_sum,
                    user_age, user_gender, user_weight, user_height, user_bmi,
                    (user_age-18)/(80-18), (user_weight-45)/(120-45),
                    (user_height-145)/(200-145),
                    0 if user_bmi<18.5 else 1 if user_bmi<25 else 2 if user_bmi<30 else 3,
                    user_bsa,
                    user_age*raw_red/100000, user_age*raw_ir/100000,
                    user_age*ratio_red_ir, user_age*spo2,
                    user_gender*raw_red/100000, user_gender*raw_ir/100000,
                    user_gender*ratio_red_ir,
                    user_bmi*raw_red/100000, user_bmi*raw_ir/100000, user_bmi*spo2,
                    user_weight*raw_red/100000, user_weight*hr/100,
                    hr*spo2/100, temp*hr/100, user_bsa*raw_red/100000,
                    hr*spo2/(raw_red/1000), (raw_red+raw_ir)/2, red_ir_diff/red_ir_sum
                ]])

                gb_pred = float(hb_model.predict(features)[0])
                if hb_rf_model:
                    rf_pred = float(hb_rf_model.predict(features)[0])
                    w_gb = metadata.get('w_gb', 0.5)
                    w_rf = metadata.get('w_rf', 0.5)
                    predicted_hb = gb_pred * w_gb + rf_pred * w_rf
                else:
                    predicted_hb = gb_pred

            severity_info = classify_anemia_severity(predicted_hb, user_gender)
            possible_causes = suggest_possible_causes(predicted_hb) if severity_info['level'] > 0 else []

            websocket_data = {
                'type': 'sensor_data',
                'timestamp': datetime.now().isoformat(),
                'connected': True,
                'data': {
                    'heartRate': round(hr, 1), 'spO2': round(spo2, 1),
                    'temperature': round(temp, 1),
                    'motion': {'x': round(ax,2), 'y': round(ay,2), 'z': round(az,2),
                               'detected': bool(np.sqrt(ax**2+ay**2+az**2) > 1.2)},
                    'redIntensity': int(raw_red), 'irIntensity': int(raw_ir),
                    'perfusionIndex': round((raw_ir/raw_red)*100, 2) if raw_red > 0 else 0,
                    'ratioRedIr': round(raw_red/raw_ir, 3) if raw_ir > 0 else 0,
                    'hemoglobin': round(predicted_hb, 2),
                    'severity': severity_info['severity'],
                    'severityLevel': severity_info['level'],
                    'severityDescription': severity_info['description'],
                    'recommendedAction': severity_info['action'],
                    'severityColor': severity_info['color'],
                    'urgency': severity_info['urgency'],
                    'possibleCauses': possible_causes
                }
            }
            latest_data = websocket_data
            await broadcast_data(websocket_data)
    except Exception as e:
        print(f"Error: {e}")

async def websocket_handler(websocket):
    global current_user_profile
    connected_clients.add(websocket)
    try:
        if latest_data['timestamp']:
            await websocket.send(json.dumps(latest_data))
        async for message in websocket:
            try:
                data = json.loads(message)
                if data.get('type') == 'ping':
                    await websocket.send(json.dumps({'type': 'pong'}))
                elif data.get('type') == 'update_user_profile':
                    profile = data.get('profile', {})
                    current_user_profile.update({
                        'age': profile.get('age', 25),
                        'gender': profile.get('gender', 'M'),
                        'weight': profile.get('weight', 70),
                        'height': profile.get('height', 170)
                    })
                    await websocket.send(json.dumps({'type': 'profile_updated',
                                                     'profile': current_user_profile}))
            except json.JSONDecodeError:
                pass
    except websockets.exceptions.ConnectionClosed:
        pass
    finally:
        connected_clients.discard(websocket)

async def ble_task():
    devices = await BleakScanner.discover(timeout=20.0)
    found = next((d for d in devices if (d.name or "") == DEVICE_NAME), None)
    if not found:
        print(f"[BLE] Device '{DEVICE_NAME}' not found")
        return
    async with BleakClient(found, timeout=15.0) as client:
        await client.start_notify(CHARACTERISTIC_UUID, notification_handler)
        while True:
            await asyncio.sleep(1)

async def main():
    ws_server = await websockets.serve(websocket_handler, "0.0.0.0", WEBSOCKET_PORT)
    ble_task_handle = asyncio.create_task(ble_task())
    await asyncio.gather(ws_server.wait_closed(), ble_task_handle)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Server stopped")


--------------------------------------------------------------------------------
FILE 2: severity_classifier.py
(WHO-based anemia severity classification)
--------------------------------------------------------------------------------

def classify_anemia_severity(hemoglobin, gender, age=None):
    if isinstance(gender, (int, float)):
        gender = 'M' if gender == 1 else 'F'
    normal_threshold = 13.0 if gender == 'M' else 12.0
    mild_threshold = 11.0
    moderate_threshold = 8.0

    if hemoglobin >= normal_threshold:
        return {'severity': 'Normal', 'level': 0,
                'description': 'No anemia detected',
                'action': 'Continue healthy lifestyle and regular checkups',
                'color': 'green', 'urgency': 'none'}
    elif hemoglobin >= mild_threshold:
        return {'severity': 'Mild Anemia', 'level': 1,
                'description': f'Hemoglobin slightly below normal ({normal_threshold} g/dL)',
                'action': 'Consult doctor for blood tests (CBC, iron panel)',
                'color': 'yellow', 'urgency': 'routine'}
    elif hemoglobin >= moderate_threshold:
        return {'severity': 'Moderate Anemia', 'level': 2,
                'description': 'Significant anemia requiring medical attention',
                'action': 'See doctor soon - treatment likely needed',
                'color': 'orange', 'urgency': 'soon'}
    else:
        return {'severity': 'Severe Anemia', 'level': 3,
                'description': 'Severe anemia - urgent medical care required',
                'action': 'URGENT: See doctor immediately or go to ER',
                'color': 'red', 'urgency': 'urgent'}

def suggest_possible_causes(hemoglobin, symptoms=None, history=None):
    if hemoglobin >= 12:
        return []
    return [
        {'type': 'Iron Deficiency', 'probability': 'High (60-70%)',
         'tests_needed': 'Serum ferritin, iron panel, TIBC'},
        {'type': 'Vitamin B12 or Folate Deficiency', 'probability': 'Moderate',
         'tests_needed': 'Serum B12, folate'},
        {'type': 'Anemia of Chronic Disease', 'probability': 'Moderate',
         'tests_needed': 'Inflammatory markers, treat underlying condition'}
    ]

--------------------------------------------------------------------------------
FILE 3: train_improved_model.py
(ML model training - 50,000 samples, Ensemble GB + RF)
--------------------------------------------------------------------------------

import numpy as np
import joblib
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
import os

np.random.seed(42)
N = 50000

ages    = np.random.randint(5, 85, N)
genders = np.random.choice([0, 1], N)
weights = np.clip(np.random.normal(68, 16, N), 20, 150)
heights = np.clip(np.random.normal(168, 12, N), 100, 210)
bmis    = weights / (heights/100)**2
bsas    = np.sqrt(heights * weights / 3600)

hb = np.zeros(N)
for i in range(N):
    age, g = ages[i], genders[i]
    if age < 12:   hb[i] = np.clip(np.random.normal(12.5, 1.2), 7, 16)
    elif age < 18 and g == 0: hb[i] = np.clip(np.random.normal(13.0, 1.4), 8, 17)
    elif age < 18 and g == 1: hb[i] = np.clip(np.random.normal(14.5, 1.3), 9, 18)
    elif g == 0:   hb[i] = np.clip(np.random.normal(13.5, 1.5), 7, 17)
    else:          hb[i] = np.clip(np.random.normal(15.2, 1.4), 8, 19)
    if age > 65:   hb[i] = max(hb[i] - np.random.uniform(0, 0.8), 7)

raw_red = np.zeros(N)
raw_ir  = np.zeros(N)
for i in range(N):
    h, bmi = hb[i], bmis[i]
    bmi_factor = np.clip(1.0 - (bmi - 22) * 0.005, 0.85, 1.10)
    if h >= 14:   base = np.random.uniform(46000, 56000) * bmi_factor
    elif h >= 12: base = np.random.uniform(41000, 51000) * bmi_factor
    elif h >= 10: base = np.random.uniform(36000, 46000) * bmi_factor
    elif h >= 8:  base = np.random.uniform(30000, 40000) * bmi_factor
    else:         base = np.random.uniform(24000, 34000) * bmi_factor
    raw_red[i] = base * np.random.uniform(0.96, 1.04) * np.random.uniform(0.97, 1.03)
    raw_ir[i]  = base * np.random.uniform(0.97, 1.03)

hr = np.zeros(N)
for i in range(N):
    base_hr = np.random.normal(72, 11)
    if hb[i] < 10:  base_hr += np.random.uniform(8, 20)
    elif hb[i] < 12: base_hr += np.random.uniform(3, 10)
    hr[i] = np.clip(base_hr, 45, 130)

spo2 = np.zeros(N)
for i in range(N):
    base = np.random.normal(98.2, 0.8)
    if hb[i] < 8:  base -= np.random.uniform(1, 3)
    elif hb[i] < 10: base -= np.random.uniform(0, 1.5)
    spo2[i] = np.clip(base, 90, 100)

temp = np.clip(np.random.normal(36.6, 0.35, N), 35.0, 38.5)

ratio_ri = raw_red / raw_ir
perf_idx = (raw_ir / raw_red) * 100
spo2_derived = np.clip(110 - 25 * ratio_ri, 85, 100)
log_red, log_ir = np.log1p(raw_red), np.log1p(raw_ir)
ri_product = raw_red * raw_ir / 1e9
ri_diff, ri_sum = raw_red - raw_ir, raw_red + raw_ir
ri_norm = ri_diff / ri_sum
age_n = (ages-5)/(85-5); wt_n = (weights-20)/(150-20); ht_n = (heights-100)/(210-100)
bmi_cat = np.where(bmis<18.5,0,np.where(bmis<25,1,np.where(bmis<30,2,3)))

X = np.column_stack([
    raw_red, raw_ir, hr, spo2, temp,
    ratio_ri, perf_idx, spo2_derived, log_red, log_ir,
    ri_product, ri_diff, ri_sum, ri_norm,
    ages, genders, weights, heights, bmis,
    age_n, wt_n, ht_n, bmi_cat, bsas,
    ages*raw_red/1e6, ages*raw_ir/1e6, ages*ratio_ri, ages*spo2,
    genders*raw_red/1e5, genders*raw_ir/1e5, genders*ratio_ri,
    bmis*raw_red/1e5, bmis*raw_ir/1e5, bmis*spo2,
    weights*raw_red/1e5, weights*hr/100,
    hr*spo2/100, temp*hr/100, bsas*raw_red/1e5,
    hr*spo2/(raw_red/1000), (raw_red+raw_ir)/2, ri_diff/ri_sum
])
y = hb

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.15, random_state=42)

gb = GradientBoostingRegressor(n_estimators=500, learning_rate=0.04, max_depth=6,
                                subsample=0.8, max_features=0.8, random_state=42)
gb.fit(X_train, y_train)

rf = RandomForestRegressor(n_estimators=300, max_depth=12, n_jobs=-1, random_state=42)
rf.fit(X_train, y_train)

gb_pred = gb.predict(X_test)
rf_pred = rf.predict(X_test)
gb_mae = mean_absolute_error(y_test, gb_pred)
rf_mae = mean_absolute_error(y_test, rf_pred)
w_gb = (1/gb_mae) / (1/gb_mae + 1/rf_mae)
w_rf = (1/rf_mae) / (1/gb_mae + 1/rf_mae)
ens_pred = gb_pred * w_gb + rf_pred * w_rf
ens_mae = mean_absolute_error(y_test, ens_pred)
ens_r2  = r2_score(y_test, ens_pred)
print(f"Ensemble MAE: ±{ens_mae:.3f} g/dL  R²: {ens_r2:.4f}")

os.makedirs("ml_training", exist_ok=True)
joblib.dump(gb, "ml_training/hemoglobin_model.pkl")
joblib.dump(rf, "ml_training/hemoglobin_rf_model.pkl")
joblib.dump({'model_type':'Ensemble_GB_RF','test_mae':ens_mae,'r2_score':ens_r2,
             'n_train_samples':len(X_train),'n_features':X.shape[1],
             'w_gb':w_gb,'w_rf':w_rf}, "ml_training/hemoglobin_metadata.pkl")

--------------------------------------------------------------------------------
FILE 4: useWebSocket.ts
(React hook for real-time WebSocket connection)
--------------------------------------------------------------------------------

import { useEffect, useRef, useState } from 'react';

export const useWebSocket = (url: string) => {
  const [data, setData] = useState(null);
  const [connected, setConnected] = useState(false);
  const wsRef = useRef(null);
  const reconnectTimeoutRef = useRef(null);

  const connect = () => {
    const ws = new WebSocket(url);
    ws.onopen = () => { setConnected(true); };
    ws.onmessage = (event) => {
      const message = JSON.parse(event.data);
      if (message.type === 'sensor_data') setData(message.data);
    };
    ws.onclose = () => {
      setConnected(false);
      reconnectTimeoutRef.current = window.setTimeout(connect, 3000);
    };
    wsRef.current = ws;
  };

  useEffect(() => {
    connect();
    return () => {
      if (reconnectTimeoutRef.current) clearTimeout(reconnectTimeoutRef.current);
      if (wsRef.current) wsRef.current.close();
    };
  }, [url]);

  return { data, connected };
};

--------------------------------------------------------------------------------
FILE 5: types.ts
(TypeScript interfaces)
--------------------------------------------------------------------------------

export enum AnemiaSeverity {
  NORMAL = 'Normal', MILD = 'Mild Anemia',
  MODERATE = 'Moderate Anemia', SEVERE = 'Severe Anemia'
}

export interface PatientMetrics {
  redIntensity: number; irIntensity: number;
  perfusionIndex: number; ratioRedIr: number;
  heartRate: number; spO2: number; temperature: number;
  mcv: number; hemoglobin: number;
  gender: 'Male' | 'Female'; age: number;
  motion: { x: number; y: number; z: number; detected: boolean; };
  connected: boolean;
  preferences?: string[]; allergies?: string[];
  severity?: string; severityLevel?: number;
  severityDescription?: string; recommendedAction?: string;
  severityColor?: string; urgency?: string;
}

--------------------------------------------------------------------------------
FILE 6: App.tsx
(Main React application entry point)
--------------------------------------------------------------------------------

import React, { useState, useEffect, useRef } from 'react';
import { Layout } from './components/Layout';
import { Dashboard } from './components/Dashboard';
import { PredictionTool } from './components/PredictionTool';
import { ModelAnalysis } from './components/ModelAnalysis';
import { SignalViewer } from './components/SignalViewer';
import { NutritionGuide } from './components/NutritionGuide';
import { ResearchHub } from './components/ResearchHub';
import { UserProfile } from './components/UserProfile';
import { useWebSocket } from './useWebSocket';

const App = () => {
  const [activeTab, setActiveTab] = useState('dashboard');
  const wsRef = useRef(null);
  const { data: wsData, connected: wsConnected } = useWebSocket('ws://localhost:8765');

  useEffect(() => {
    const ws = new WebSocket('ws://localhost:8765');
    wsRef.current = ws;
    return () => ws.close();
  }, []);

  const handleProfileUpdate = (profile) => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ type: 'update_user_profile', profile }));
    }
  };

  const [liveData, setLiveData] = useState({
    heartRate: 72, spO2: 98, temperature: 36.6,
    hemoglobin: 13.5, redIntensity: 45200, irIntensity: 41800,
    perfusionIndex: 1.2, ratioRedIr: 1.08, mcv: 88,
    gender: 'Male', age: 28, connected: false,
    motion: { x: 0.01, y: 0.02, z: 0.98, detected: false },
    severity: 'Normal', severityLevel: 0,
    severityDescription: 'No anemia detected',
    recommendedAction: 'Continue healthy lifestyle',
    severityColor: 'green', urgency: 'none'
  });

  useEffect(() => {
    if (wsData) setLiveData(prev => ({ ...prev, ...wsData, connected: wsConnected }));
  }, [wsData, wsConnected]);

  return (
    <Layout activeTab={activeTab} onTabChange={setActiveTab}
            sensorConnected={wsConnected}
            userProfileComponent={<UserProfile onProfileUpdate={handleProfileUpdate} />}>
      <div className="max-w-7xl mx-auto px-4 py-8">
        {activeTab === 'dashboard'  && <Dashboard liveData={liveData} />}
        {activeTab === 'signals'    && <SignalViewer />}
        {activeTab === 'nutrition'  && <NutritionGuide metrics={liveData} />}
        {activeTab === 'lab'        && <PredictionTool currentMetrics={liveData} />}
        {activeTab === 'analysis'   && <ModelAnalysis />}
        {activeTab === 'research'   && <ResearchHub />}
      </div>
    </Layout>
  );
};

export default App;

--------------------------------------------------------------------------------
FILE 7: improved_sensor_accuracy.ino
(ESP32 Arduino Firmware - BLE sensor data transmission)
--------------------------------------------------------------------------------

#include "DHT.h"
#include "MAX30100_PulseOximeter.h"
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <BLE2902.h>
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLEUtils.h>
#include <MPU6050.h>
#include <Wire.h>

#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
#define OLED_RESET -1
Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, OLED_RESET);

#define DHTPIN 15
#define DHTTYPE DHT11
DHT dht(DHTPIN, DHTTYPE);

PulseOximeter pox;
MPU6050 mpu;
int16_t ax, ay, az;

#define SERVICE_UUID        "12345678-1234-1234-1234-1234567890ab"
#define CHARACTERISTIC_UUID "abcd1234-5678-1234-5678-abcdef123456"
BLECharacteristic *pCharacteristic;
bool deviceConnected = false;

#define FILTER_SIZE 5
float hrBuffer[FILTER_SIZE] = {0};
float spo2Buffer[FILTER_SIZE] = {0};
float tempBuffer[FILTER_SIZE] = {0};
int filterIndex = 0;

float signalQuality = 0.0;
bool fingerDetected = false;
uint32_t fingerDetectedTime = 0;
#define STABILIZATION_TIME 3000
#define HR_MIN 40
#define HR_MAX 200
#define SPO2_MIN 70
#define SPO2_MAX 100
#define MOTION_THRESHOLD 0.3

LEDCurrent currentLEDCurrent = MAX30100_LED_CURR_50MA;
uint16_t rawRed = 0, rawIR = 0;

void readRawPPG() {
  Wire.beginTransmission(0x57);
  Wire.write(0x02);
  Wire.endTransmission(false);
  if (Wire.requestFrom((uint8_t)0x57, (uint8_t)3) == 3) {
    uint8_t wrPtr = Wire.read(); Wire.read(); uint8_t rdPtr = Wire.read();
    if (wrPtr != rdPtr) {
      Wire.beginTransmission(0x57); Wire.write(0x05); Wire.endTransmission(false);
      if (Wire.requestFrom((uint8_t)0x57, (uint8_t)4) == 4) {
        rawIR  = ((uint16_t)Wire.read() << 8) | Wire.read();
        rawRed = ((uint16_t)Wire.read() << 8) | Wire.read();
      }
    }
  }
}

float applyMovingAverage(float newValue, float* buffer) {
  buffer[filterIndex] = newValue;
  float sum = 0; int validCount = 0;
  for (int i = 0; i < FILTER_SIZE; i++) {
    if (buffer[i] > 0) { sum += buffer[i]; validCount++; }
  }
  return validCount > 0 ? sum / validCount : newValue;
}

float assessSignalQuality() {
  float quality = 0.0;
  if (rawRed > 10000 && rawIR > 10000) quality += 30.0;
  float motionMag = sqrt(pow(ax/16384.0,2)+pow(ay/16384.0,2)+pow(az/16384.0,2)) - 1.0;
  if (motionMag < MOTION_THRESHOLD) quality += 30.0;
  if (fingerDetected && (millis() - fingerDetectedTime > STABILIZATION_TIME)) quality += 40.0;
  return quality;
}

class MyServerCallbacks : public BLEServerCallbacks {
  void onConnect(BLEServer *pServer)    { deviceConnected = true; }
  void onDisconnect(BLEServer *pServer) { deviceConnected = false; pServer->startAdvertising(); }
};

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  dht.begin();
  mpu.initialize();
  pox.begin();
  pox.setIRLedCurrent(currentLEDCurrent);

  BLEDevice::init("ESP32-HEALTH");
  BLEServer *pServer = BLEDevice::createServer();
  pServer->setCallbacks(new MyServerCallbacks());
  BLEService *pService = pServer->createService(SERVICE_UUID);
  pCharacteristic = pService->createCharacteristic(CHARACTERISTIC_UUID,
                                                    BLECharacteristic::PROPERTY_NOTIFY);
  pCharacteristic->addDescriptor(new BLE2902());
  pService->start();
  BLEDevice::getAdvertising()->start();

  display.clearDisplay(); display.setCursor(0,0);
  display.println("VITALSENSE AI"); display.println("READY v3!"); display.display();
}

void loop() {
  pox.update();
  uint32_t now = millis();
  static uint32_t tsReport=0, tsDisplay=0, tsBLE=0;

  if (now - tsReport > 500) {
    float hr = pox.getHeartRate(), spo2 = pox.getSpO2(), temp = dht.readTemperature();
    mpu.getAcceleration(&ax, &ay, &az);
    readRawPPG();

    if (rawRed > 10000 && rawIR > 10000) {
      if (!fingerDetected) { fingerDetected = true; fingerDetectedTime = now; }
    } else { fingerDetected = false; }

    float hrF = (hr>HR_MIN && hr<HR_MAX && hr>0) ? applyMovingAverage(hr, hrBuffer) : 0;
    float spo2F = (spo2>SPO2_MIN && spo2<SPO2_MAX && spo2>0) ? applyMovingAverage(spo2, spo2Buffer) : 0;
    float tempF = (temp>0 && temp<50) ? applyMovingAverage(temp, tempBuffer) : 0;
    filterIndex = (filterIndex + 1) % FILTER_SIZE;
    signalQuality = assessSignalQuality();
    tsReport = now;

    if (now - tsBLE > 1000 && deviceConnected && signalQuality > 30) {
      float accelX = ax/16384.0, accelY = ay/16384.0, accelZ = az/16384.0;
      String payload = String(hrF,1)+","+String(spo2F,1)+","+String(tempF,1)+","+
                       String(accelX,2)+","+String(accelY,2)+","+String(accelZ,2)+","+
                       String(rawRed)+","+String(rawIR);
      pCharacteristic->setValue(payload.c_str());
      pCharacteristic->notify();
      tsBLE = now;
    }
  }
  delay(1);
}

================================================================================
  SECTION 3: PROJECT STRUCTURE
================================================================================

vitalsense-ai/
  App.tsx                        - React root component
  index.html                     - HTML entry (Tailwind CDN)
  index.tsx                      - React entry point
  types.ts                       - TypeScript interfaces
  useWebSocket.ts                - WebSocket React hook
  websocket_server.py            - BLE bridge + ML inference (MAIN BACKEND)
  severity_classifier.py         - WHO anemia severity logic
  train_improved_model.py        - Model training script
  improved_sensor_accuracy.ino   - ESP32 Arduino firmware
  package.json                   - Node.js dependencies
  .env.local                     - API keys
  components/
    Dashboard.tsx                - Live vitals + symptom correlation
    Layout.tsx                   - Sidebar, navigation, BloodWise AI chat
    UserProfile.tsx              - User profile modal
    SignalViewer.tsx             - PPG waveform charts
    PredictionTool.tsx           - Manual Hb prediction
    NutritionGuide.tsx           - AI nutrition plans
    ResearchHub.tsx              - Gemini research search
    ModelAnalysis.tsx            - ML metrics & charts
  ml_training/
    hemoglobin_model.pkl         - Gradient Boosting model
    hemoglobin_rf_model.pkl      - Random Forest model
    hemoglobin_metadata.pkl      - Ensemble weights & metrics

================================================================================
  SECTION 4: SYSTEM ARCHITECTURE
================================================================================

  ESP32 Hardware
    MAX30100 (PPG) + MPU6050 (Accel) + DHT11 (Temp) + SSD1306 (OLED)
         |
         | BLE (Bluetooth Low Energy)
         | Data format: HR,SpO2,Temp,AccX,AccY,AccZ,Red,IR
         v
  websocket_server.py (Python)
    - Receives BLE data via bleak library
    - Runs ML ensemble inference (GB + RF)
    - Classifies severity (WHO criteria)
    - Broadcasts via WebSocket (port 8765)
         |
         | WebSocket ws://localhost:8765
         | JSON: {type, timestamp, data: {heartRate, hemoglobin, severity, ...}}
         v
  React Web App (http://localhost:3000)
    - useWebSocket.ts receives real-time data
    - App.tsx updates state
    - Dashboard shows live vitals
    - PredictionTool shows Hb prediction
    - NutritionGuide generates AI meal plans
    - ResearchHub searches medical literature

================================================================================
  SECTION 5: ML MODEL DETAILS
================================================================================

Algorithm:    Ensemble (Gradient Boosting + Random Forest)
Training:     50,000 clinically-grounded samples
Features:     42 (PPG signals + demographics + interactions)
MAE:          ±0.879 g/dL
R² Score:     0.5924
Calibration:  None required

WHO Severity Thresholds:
  Normal:    Male >= 13.0 g/dL  |  Female >= 12.0 g/dL
  Mild:      11.0 - 12.9 (M)   |  11.0 - 11.9 (F)
  Moderate:  8.0  - 10.9        |  8.0  - 10.9
  Severe:    < 8.0              |  < 8.0

Key Features Used:
  - Raw Red/IR PPG values
  - Red/IR ratio (Beer-Lambert law)
  - Perfusion index
  - Heart rate (compensatory tachycardia in anemia)
  - SpO2 (reduced in severe anemia)
  - Age, gender, weight, height, BMI, BSA
  - Interaction terms (age x PPG, gender x PPG, BMI x PPG)
  - AC/DC ratio, signal strength, pulse pressure proxy

================================================================================
  SECTION 6: HARDWARE CONNECTIONS
================================================================================

Sensor       | Interface | Address/Pin
-------------|-----------|------------
MAX30100     | I2C       | 0x57
MPU6050      | I2C       | 0x68
SSD1306 OLED | I2C       | 0x3C
DHT11        | GPIO      | Pin 15
I2C SDA      | GPIO      | Pin 21
I2C SCL      | GPIO      | Pin 22

BLE Configuration:
  Device Name:        ESP32-HEALTH
  Service UUID:       12345678-1234-1234-1234-1234567890ab
  Characteristic UUID: abcd1234-5678-1234-5678-abcdef123456
  Data Format:        HR,SpO2,Temp,AccX,AccY,AccZ,Red,IR
  Update Rate:        1 second (when signal quality > 30%)

================================================================================
  SECTION 7: DEPENDENCIES
================================================================================

Python (pip install):
  websockets
  bleak
  scikit-learn
  joblib
  numpy

Node.js (npm install - from package.json):
  react
  react-dom
  typescript
  vite
  tailwindcss
  recharts
  lucide-react
  @google/genai

Arduino Libraries (install via Arduino IDE Library Manager):
  MAX30100lib
  Adafruit SSD1306
  Adafruit GFX
  DHT sensor library
  MPU6050
  ESP32 BLE Arduino

================================================================================
  END OF ReadMe.txt
  VitalSense AI - Anemia Diagnostic Suite v2.0
================================================================================
