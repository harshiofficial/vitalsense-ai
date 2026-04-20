================================================================================
  VITALSENSE AI — IMPLEMENTATION CODE
  All Source Code Files
================================================================================

PROJECT: VitalSense AI - Anemia Diagnostic Suite
DESCRIPTION: Real-time hemoglobin prediction using ESP32 wearable sensor,
             ML ensemble model, and React web dashboard.

================================================================================
FILE 1: websocket_server.py  (Main Backend - BLE Bridge + ML Inference)
================================================================================

import asyncio, json, joblib, numpy as np, os, websockets
from datetime import datetime
from bleak import BleakClient, BleakScanner
from severity_classifier import classify_anemia_severity, suggest_possible_causes

DEVICE_NAME = "ESP32-HEALTH"
CHARACTERISTIC_UUID = "abcd1234-5678-1234-5678-abcdef123456"
WEBSOCKET_PORT = 8765
MODEL_DIR = "ml_training"

hb_model = joblib.load(os.path.join(MODEL_DIR, "hemoglobin_model.pkl"))
rf_path = os.path.join(MODEL_DIR, "hemoglobin_rf_model.pkl")
hb_rf_model = joblib.load(rf_path) if os.path.exists(rf_path) else None
meta_path = os.path.join(MODEL_DIR, "hemoglobin_metadata.pkl")
metadata = joblib.load(meta_path) if os.path.exists(meta_path) else {}

connected_clients = set()
current_user_profile = {'age': 25, 'gender': 'M', 'weight': 70, 'height': 170}
latest_data = {'type': 'sensor_data', 'timestamp': None, 'connected': False, 'data': {}}

async def broadcast_data(data):
    if connected_clients:
        msg = json.dumps(data)
        dead = set()
        for c in connected_clients:
            try: await c.send(msg)
            except: dead.add(c)
        connected_clients.difference_update(dead)

async def notification_handler(sender, data):
    global latest_data
    try:
        vals = data.decode('utf-8').strip().split(',')
        if len(vals) < 8: return
        hr, spo2, temp = float(vals[0]), float(vals[1]), float(vals[2])
        ax, ay, az = float(vals[3]), float(vals[4]), float(vals[5])
        raw_red, raw_ir = float(vals[6]), float(vals[7])

        u = current_user_profile
        age, gender = u['age'], 1 if u['gender']=='M' else 0
        weight, height = u['weight'], u['height']
        bmi = weight / ((height/100)**2)
        bsa = np.sqrt(height * weight / 3600)

        ratio = raw_red / raw_ir
        perf  = (raw_ir / raw_red) * 100
        ri_diff, ri_sum = raw_red - raw_ir, raw_red + raw_ir

        features = np.array([[
            raw_red, raw_ir, hr, spo2, temp,
            ratio, perf, np.clip(110-25*ratio,85,100),
            np.log1p(raw_red), np.log1p(raw_ir),
            raw_red*raw_ir, ri_diff, ri_sum,
            age, gender, weight, height, bmi,
            (age-18)/(80-18), (weight-45)/(120-45), (height-145)/(200-145),
            0 if bmi<18.5 else 1 if bmi<25 else 2 if bmi<30 else 3, bsa,
            age*raw_red/1e5, age*raw_ir/1e5, age*ratio, age*spo2,
            gender*raw_red/1e5, gender*raw_ir/1e5, gender*ratio,
            bmi*raw_red/1e5, bmi*raw_ir/1e5, bmi*spo2,
            weight*raw_red/1e5, weight*hr/100,
            hr*spo2/100, temp*hr/100, bsa*raw_red/1e5,
            hr*spo2/(raw_red/1000), (raw_red+raw_ir)/2, ri_diff/ri_sum
        ]])

        gb_pred = float(hb_model.predict(features)[0])
        if hb_rf_model:
            rf_pred = float(hb_rf_model.predict(features)[0])
            w_gb, w_rf = metadata.get('w_gb',0.5), metadata.get('w_rf',0.5)
            hb = gb_pred*w_gb + rf_pred*w_rf
        else:
            hb = gb_pred

        sev = classify_anemia_severity(hb, gender)
        causes = suggest_possible_causes(hb) if sev['level'] > 0 else []

        latest_data = {
            'type': 'sensor_data', 'timestamp': datetime.now().isoformat(),
            'connected': True,
            'data': {
                'heartRate': round(hr,1), 'spO2': round(spo2,1),
                'temperature': round(temp,1),
                'motion': {'x':round(ax,2),'y':round(ay,2),'z':round(az,2),
                           'detected': bool(np.sqrt(ax**2+ay**2+az**2)>1.2)},
                'redIntensity': int(raw_red), 'irIntensity': int(raw_ir),
                'perfusionIndex': round(perf,2), 'ratioRedIr': round(ratio,3),
                'hemoglobin': round(hb,2),
                'severity': sev['severity'], 'severityLevel': sev['level'],
                'severityDescription': sev['description'],
                'recommendedAction': sev['action'],
                'severityColor': sev['color'], 'urgency': sev['urgency'],
                'possibleCauses': causes
            }
        }
        await broadcast_data(latest_data)
    except Exception as e:
        print(f"Error: {e}")

async def websocket_handler(websocket):
    global current_user_profile
    connected_clients.add(websocket)
    try:
        if latest_data['timestamp']:
            await websocket.send(json.dumps(latest_data))
        async for msg in websocket:
            try:
                d = json.loads(msg)
                if d.get('type') == 'ping':
                    await websocket.send(json.dumps({'type':'pong'}))
                elif d.get('type') == 'update_user_profile':
                    p = d.get('profile', {})
                    current_user_profile.update({
                        'age': p.get('age',25), 'gender': p.get('gender','M'),
                        'weight': p.get('weight',70), 'height': p.get('height',170)
                    })
                    await websocket.send(json.dumps({'type':'profile_updated',
                                                     'profile':current_user_profile}))
            except: pass
    except: pass
    finally: connected_clients.discard(websocket)

async def ble_task():
    devices = await BleakScanner.discover(timeout=20.0)
    found = next((d for d in devices if (d.name or "")==DEVICE_NAME), None)
    if not found: print(f"[BLE] {DEVICE_NAME} not found"); return
    async with BleakClient(found, timeout=15.0) as client:
        await client.start_notify(CHARACTERISTIC_UUID, notification_handler)
        while True: await asyncio.sleep(1)

async def main():
    ws_server = await websockets.serve(websocket_handler, "0.0.0.0", WEBSOCKET_PORT)
    await asyncio.gather(ws_server.wait_closed(), asyncio.create_task(ble_task()))

if __name__ == "__main__":
    try: asyncio.run(main())
    except KeyboardInterrupt: print("Server stopped")

================================================================================
FILE 2: severity_classifier.py  (WHO Anemia Classification)
================================================================================

def classify_anemia_severity(hemoglobin, gender, age=None):
    if isinstance(gender, (int, float)):
        gender = 'M' if gender == 1 else 'F'
    normal = 13.0 if gender == 'M' else 12.0

    if hemoglobin >= normal:
        return {'severity':'Normal','level':0,
                'description':'No anemia detected',
                'action':'Continue healthy lifestyle',
                'color':'green','urgency':'none'}
    elif hemoglobin >= 11.0:
        return {'severity':'Mild Anemia','level':1,
                'description':f'Hemoglobin below normal ({normal} g/dL)',
                'action':'Consult doctor for CBC, iron panel',
                'color':'yellow','urgency':'routine'}
    elif hemoglobin >= 8.0:
        return {'severity':'Moderate Anemia','level':2,
                'description':'Significant anemia requiring medical attention',
                'action':'See doctor soon - treatment likely needed',
                'color':'orange','urgency':'soon'}
    else:
        return {'severity':'Severe Anemia','level':3,
                'description':'Severe anemia - urgent care required',
                'action':'URGENT: See doctor immediately or go to ER',
                'color':'red','urgency':'urgent'}

def suggest_possible_causes(hemoglobin, symptoms=None, history=None):
    if hemoglobin >= 12: return []
    return [
        {'type':'Iron Deficiency','probability':'High (60-70%)',
         'tests_needed':'Serum ferritin, iron panel, TIBC'},
        {'type':'Vitamin B12/Folate Deficiency','probability':'Moderate',
         'tests_needed':'Serum B12, folate'},
        {'type':'Anemia of Chronic Disease','probability':'Moderate',
         'tests_needed':'Inflammatory markers'}
    ]

================================================================================
FILE 3: train_improved_model.py  (ML Model Training - 50,000 samples)
================================================================================

import numpy as np, joblib, os
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score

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
    if age < 12:          hb[i] = np.clip(np.random.normal(12.5,1.2), 7, 16)
    elif age<18 and g==0: hb[i] = np.clip(np.random.normal(13.0,1.4), 8, 17)
    elif age<18 and g==1: hb[i] = np.clip(np.random.normal(14.5,1.3), 9, 18)
    elif g==0:            hb[i] = np.clip(np.random.normal(13.5,1.5), 7, 17)
    else:                 hb[i] = np.clip(np.random.normal(15.2,1.4), 8, 19)
    if age > 65: hb[i] = max(hb[i] - np.random.uniform(0,0.8), 7)

raw_red = np.zeros(N); raw_ir = np.zeros(N)
for i in range(N):
    h, bmi = hb[i], bmis[i]
    bf = np.clip(1.0-(bmi-22)*0.005, 0.85, 1.10)
    if h>=14:   base = np.random.uniform(46000,56000)*bf
    elif h>=12: base = np.random.uniform(41000,51000)*bf
    elif h>=10: base = np.random.uniform(36000,46000)*bf
    elif h>=8:  base = np.random.uniform(30000,40000)*bf
    else:       base = np.random.uniform(24000,34000)*bf
    raw_red[i] = base * np.random.uniform(0.96,1.04) * np.random.uniform(0.97,1.03)
    raw_ir[i]  = base * np.random.uniform(0.97,1.03)

hr = np.zeros(N)
for i in range(N):
    bhr = np.random.normal(72,11)
    if hb[i]<10: bhr += np.random.uniform(8,20)
    elif hb[i]<12: bhr += np.random.uniform(3,10)
    hr[i] = np.clip(bhr, 45, 130)

spo2 = np.zeros(N)
for i in range(N):
    b = np.random.normal(98.2,0.8)
    if hb[i]<8: b -= np.random.uniform(1,3)
    elif hb[i]<10: b -= np.random.uniform(0,1.5)
    spo2[i] = np.clip(b, 90, 100)

temp = np.clip(np.random.normal(36.6,0.35,N), 35.0, 38.5)
ratio = raw_red/raw_ir; perf = (raw_ir/raw_red)*100
ri_diff = raw_red-raw_ir; ri_sum = raw_red+raw_ir

X = np.column_stack([
    raw_red, raw_ir, hr, spo2, temp,
    ratio, perf, np.clip(110-25*ratio,85,100),
    np.log1p(raw_red), np.log1p(raw_ir),
    raw_red*raw_ir/1e9, ri_diff, ri_sum, ri_diff/ri_sum,
    ages, genders, weights, heights, bmis,
    (ages-5)/(85-5), (weights-20)/(150-20), (heights-100)/(210-100),
    np.where(bmis<18.5,0,np.where(bmis<25,1,np.where(bmis<30,2,3))), bsas,
    ages*raw_red/1e6, ages*raw_ir/1e6, ages*ratio, ages*spo2,
    genders*raw_red/1e5, genders*raw_ir/1e5, genders*ratio,
    bmis*raw_red/1e5, bmis*raw_ir/1e5, bmis*spo2,
    weights*raw_red/1e5, weights*hr/100,
    hr*spo2/100, temp*hr/100, bsas*raw_red/1e5,
    hr*spo2/(raw_red/1000), (raw_red+raw_ir)/2, ri_diff/ri_sum
])
y = hb

X_train,X_test,y_train,y_test = train_test_split(X,y,test_size=0.15,random_state=42)

gb = GradientBoostingRegressor(n_estimators=500,learning_rate=0.04,max_depth=6,
                                subsample=0.8,max_features=0.8,random_state=42)
gb.fit(X_train,y_train)

rf = RandomForestRegressor(n_estimators=300,max_depth=12,n_jobs=-1,random_state=42)
rf.fit(X_train,y_train)

gb_pred,rf_pred = gb.predict(X_test), rf.predict(X_test)
gb_mae,rf_mae = mean_absolute_error(y_test,gb_pred), mean_absolute_error(y_test,rf_pred)
w_gb = (1/gb_mae)/(1/gb_mae+1/rf_mae); w_rf = 1-w_gb
ens_pred = gb_pred*w_gb + rf_pred*w_rf
print(f"Ensemble MAE: ±{mean_absolute_error(y_test,ens_pred):.3f} g/dL  R²: {r2_score(y_test,ens_pred):.4f}")

os.makedirs("ml_training", exist_ok=True)
joblib.dump(gb, "ml_training/hemoglobin_model.pkl")
joblib.dump(rf, "ml_training/hemoglobin_rf_model.pkl")
joblib.dump({'model_type':'Ensemble_GB_RF','test_mae':mean_absolute_error(y_test,ens_pred),
             'r2_score':r2_score(y_test,ens_pred),'n_train_samples':len(X_train),
             'n_features':X.shape[1],'w_gb':w_gb,'w_rf':w_rf},
            "ml_training/hemoglobin_metadata.pkl")
print("Model saved to ml_training/")

================================================================================
FILE 4: useWebSocket.ts  (React WebSocket Hook)
================================================================================

import { useEffect, useRef, useState } from 'react';

export const useWebSocket = (url: string) => {
  const [data, setData] = useState<any>(null);
  const [connected, setConnected] = useState(false);
  const wsRef = useRef<WebSocket | null>(null);
  const retryRef = useRef<number | null>(null);

  const connect = () => {
    const ws = new WebSocket(url);
    ws.onopen  = () => setConnected(true);
    ws.onclose = () => {
      setConnected(false);
      retryRef.current = window.setTimeout(connect, 3000);
    };
    ws.onmessage = (e) => {
      const msg = JSON.parse(e.data);
      if (msg.type === 'sensor_data') setData(msg.data);
    };
    wsRef.current = ws;
  };

  useEffect(() => {
    connect();
    return () => {
      if (retryRef.current) clearTimeout(retryRef.current);
      wsRef.current?.close();
    };
  }, [url]);

  return { data, connected };
};

================================================================================
FILE 5: types.ts  (TypeScript Interfaces)
================================================================================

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
  motion: { x: number; y: number; z: number; detected: boolean };
  connected: boolean; preferences?: string[]; allergies?: string[];
  severity?: string; severityLevel?: number;
  severityDescription?: string; recommendedAction?: string;
  severityColor?: string; urgency?: string;
}

================================================================================
FILE 6: improved_sensor_accuracy.ino  (ESP32 Arduino Firmware)
================================================================================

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
Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, -1);
#define DHTPIN 15
DHT dht(DHTPIN, DHT11);
PulseOximeter pox;
MPU6050 mpu;
int16_t ax, ay, az;

#define SERVICE_UUID        "12345678-1234-1234-1234-1234567890ab"
#define CHARACTERISTIC_UUID "abcd1234-5678-1234-5678-abcdef123456"
BLECharacteristic *pCharacteristic;
bool deviceConnected = false;

#define FILTER_SIZE 5
float hrBuf[FILTER_SIZE]={0}, spo2Buf[FILTER_SIZE]={0}, tempBuf[FILTER_SIZE]={0};
int filterIdx = 0;
float signalQuality = 0.0;
bool fingerDetected = false;
uint32_t fingerTime = 0;
uint16_t rawRed = 0, rawIR = 0;
LEDCurrent ledCurrent = MAX30100_LED_CURR_50MA;

void readRawPPG() {
  Wire.beginTransmission(0x57); Wire.write(0x02); Wire.endTransmission(false);
  if (Wire.requestFrom((uint8_t)0x57,(uint8_t)3)==3) {
    uint8_t wr=Wire.read(); Wire.read(); uint8_t rd=Wire.read();
    if (wr!=rd) {
      Wire.beginTransmission(0x57); Wire.write(0x05); Wire.endTransmission(false);
      if (Wire.requestFrom((uint8_t)0x57,(uint8_t)4)==4) {
        rawIR=((uint16_t)Wire.read()<<8)|Wire.read();
        rawRed=((uint16_t)Wire.read()<<8)|Wire.read();
      }
    }
  }
}

float movAvg(float v, float* buf) {
  buf[filterIdx]=v; float s=0; int n=0;
  for(int i=0;i<FILTER_SIZE;i++) if(buf[i]>0){s+=buf[i];n++;}
  return n>0?s/n:v;
}

float signalQualityCheck() {
  float q=0;
  if(rawRed>10000&&rawIR>10000) q+=30;
  float m=sqrt(pow(ax/16384.0,2)+pow(ay/16384.0,2)+pow(az/16384.0,2))-1.0;
  if(m<0.3) q+=30;
  if(fingerDetected&&(millis()-fingerTime>3000)) q+=40;
  return q;
}

class BLECallbacks : public BLEServerCallbacks {
  void onConnect(BLEServer* s)    { deviceConnected=true; }
  void onDisconnect(BLEServer* s) { deviceConnected=false; s->startAdvertising(); }
};

void setup() {
  Serial.begin(115200);
  Wire.begin(21,22);
  display.begin(SSD1306_SWITCHCAPVCC,0x3C);
  dht.begin(); mpu.initialize();
  pox.begin(); pox.setIRLedCurrent(ledCurrent);

  BLEDevice::init("ESP32-HEALTH");
  BLEServer* srv = BLEDevice::createServer();
  srv->setCallbacks(new BLECallbacks());
  BLEService* svc = srv->createService(SERVICE_UUID);
  pCharacteristic = svc->createCharacteristic(CHARACTERISTIC_UUID,
                                               BLECharacteristic::PROPERTY_NOTIFY);
  pCharacteristic->addDescriptor(new BLE2902());
  svc->start(); BLEDevice::getAdvertising()->start();

  display.clearDisplay(); display.setCursor(0,0);
  display.println("VITALSENSE AI"); display.println("READY!"); display.display();
}

void loop() {
  pox.update();
  static uint32_t tR=0,tD=0,tB=0;
  uint32_t now=millis();

  if(now-tR>500) {
    float hr=pox.getHeartRate(), spo2=pox.getSpO2(), temp=dht.readTemperature();
    mpu.getAcceleration(&ax,&ay,&az);
    readRawPPG();
    if(rawRed>10000&&rawIR>10000){if(!fingerDetected){fingerDetected=true;fingerTime=now;}}
    else fingerDetected=false;
    float hrF=(hr>40&&hr<200&&hr>0)?movAvg(hr,hrBuf):0;
    float sF=(spo2>70&&spo2<100&&spo2>0)?movAvg(spo2,spo2Buf):0;
    float tF=(temp>0&&temp<50)?movAvg(temp,tempBuf):0;
    filterIdx=(filterIdx+1)%FILTER_SIZE;
    signalQuality=signalQualityCheck();
    tR=now;

    if(now-tB>1000&&deviceConnected&&signalQuality>30) {
      float aX=ax/16384.0,aY=ay/16384.0,aZ=az/16384.0;
      String p=String(hrF,1)+","+String(sF,1)+","+String(tF,1)+","+
               String(aX,2)+","+String(aY,2)+","+String(aZ,2)+","+
               String(rawRed)+","+String(rawIR);
      pCharacteristic->setValue(p.c_str());
      pCharacteristic->notify();
      tB=now;
    }
  }
  delay(1);
}

================================================================================
  END OF IMPLEMENTATION CODE
================================================================================
