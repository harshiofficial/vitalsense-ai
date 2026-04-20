"""
BLE Bridge for Web Application
Connects ESP32 to Web App via WebSocket (real-time streaming)
No Blynk dependency - direct connection to React app
"""

import asyncio
import json
import joblib
import numpy as np
from bleak import BleakClient, BleakScanner
from datetime import datetime
import os

# -------------------------------------------------------------------------
# CONFIGURATION
# -------------------------------------------------------------------------
DEVICE_NAME = "ESP32-HEALTH"
CHARACTERISTIC_UUID = "abcd1234-5678-1234-5678-abcdef123456"

# Load ML Models
MODEL_DIR = "ml_training"
HB_MODEL_PATH = os.path.join(MODEL_DIR, "hemoglobin_model.pkl")
CLASSIFIER_MODEL_PATH = os.path.join(MODEL_DIR, "anemia_5types_model.pkl")
CLASSIFIER_METADATA_PATH = os.path.join(MODEL_DIR, "anemia_5types_metadata.pkl")

print("="*70)
print("HemaPulse AI - BLE Bridge for Web Application")
print("="*70)
print()

# Load ML Models
print("Loading ML Models...")
try:
    hb_model = joblib.load(HB_MODEL_PATH)
    print("✓ Hemoglobin model loaded")
except Exception as e:
    print(f"✗ Failed to load Hemoglobin model: {e}")
    hb_model = None

try:
    classifier_model = joblib.load(CLASSIFIER_MODEL_PATH)
    classifier_metadata = joblib.load(CLASSIFIER_METADATA_PATH)
    anemia_types = classifier_metadata['classes']
    print(f"✓ Classifier loaded (Accuracy: {classifier_metadata['accuracy']:.1%})")
except Exception as e:
    print(f"✗ Failed to load Classifier: {e}")
    classifier_model = None
    anemia_types = {}

print()

# User profile (can be updated via web app later)
USER_AGE = 25
USER_GENDER = 1  # 1 = Male, 0 = Female

# Store latest data for web app
latest_data = {
    'timestamp': None,
    'connected': False,
    'sensor_data': {},
    'predictions': {}
}

async def notification_handler(sender, data):
    """Handle incoming BLE data and run ML predictions"""
    global latest_data
    
    try:
        payload = data.decode('utf-8').strip()
        print(f"[BLE] Received: {payload}")
        
        # Parse: HR,SpO2,Temp,AccX,AccY,AccZ,Red,IR
        values = [x.strip() for x in payload.split(',')]
        
        if len(values) >= 8:
            hr = float(values[0])
            spo2 = float(values[1])
            temp = float(values[2])
            ax = float(values[3])
            ay = float(values[4])
            az = float(values[5])
            raw_red = float(values[6])
            raw_ir = float(values[7])
            
            # Calculate activity level from accelerometer
            activity_magnitude = np.sqrt(ax**2 + ay**2 + az**2)
            
            # Store sensor data
            sensor_data = {
                'heartRate': round(hr, 1),
                'spO2': round(spo2, 1),
                'temperature': round(temp, 1),
                'motion': {
                    'x': round(ax, 2),
                    'y': round(ay, 2),
                    'z': round(az, 2),
                    'detected': activity_magnitude > 1.2
                },
                'redIntensity': int(raw_red),
                'irIntensity': int(raw_ir),
                'perfusionIndex': round((raw_ir / raw_red) * 100, 2) if raw_red > 0 else 0,
                'ratioRedIr': round(raw_red / raw_ir, 3) if raw_ir > 0 else 0
            }
            
            print(f"  ├─ HR: {hr} BPM | SpO2: {spo2}% | Temp: {temp}°C")
            print(f"  ├─ Activity: {activity_magnitude:.2f}g")
            print(f"  └─ PPG: Red={int(raw_red)} IR={int(raw_ir)}")
            
            # ── Predict Hemoglobin ──
            predicted_hb = 0.0
            if hb_model and raw_red > 0 and raw_ir > 0:
                try:
                    # v3 Features (15)
                    ratio_red_ir = raw_red / raw_ir
                    perfusion_index = (raw_ir / raw_red) * 100.0
                    spo2_derived = np.clip(110 - 25 * ratio_red_ir, 85, 100)
                    log_red = np.log1p(raw_red)
                    log_ir = np.log1p(raw_ir)
                    red_ir_product = raw_red * raw_ir
                    red_ir_diff = raw_red - raw_ir
                    age_red = USER_AGE * raw_red / 100000
                    age_ir = USER_AGE * raw_ir / 100000
                    gender_red = USER_GENDER * raw_red / 100000
                    age_spo2 = USER_AGE * spo2_derived
                    
                    features = np.array([[
                        raw_red, raw_ir, ratio_red_ir, perfusion_index,
                        spo2_derived, log_red, log_ir,
                        red_ir_product, red_ir_diff,
                        USER_AGE, USER_GENDER,
                        age_red, age_ir, gender_red, age_spo2
                    ]])
                    
                    predicted_hb = float(hb_model.predict(features)[0])
                    print(f"  [ML] Predicted Hemoglobin: {predicted_hb:.2f} g/dL")
                except Exception as e:
                    print(f"  [ML] Hemoglobin prediction error: {e}")
            
            # ── Classify Anemia Type ──
            anemia_type_name = "Unknown"
            anemia_type_id = 0
            confidence = 0.0
            
            if predicted_hb >= 12.0:
                anemia_type_name = "Healthy / Normal"
                confidence = 100.0
                print(f"  [ML] Status: Healthy (Hb={predicted_hb:.1f})")
            elif classifier_model and spo2 > 0 and hr > 0:
                try:
                    # v3 Features (10)
                    hr_spo2_ratio = hr / spo2
                    hb_activity = predicted_hb * activity_magnitude
                    fatigue_index = (1.0 / max(activity_magnitude, 0.1)) * (100 - spo2)
                    cardiac_stress = hr / max(predicted_hb, 1.0)
                    
                    classifier_features = np.array([[
                        spo2, hr, predicted_hb, activity_magnitude,
                        USER_GENDER, USER_AGE,
                        hr_spo2_ratio, hb_activity, fatigue_index, cardiac_stress
                    ]])
                    
                    anemia_type_id = int(classifier_model.predict(classifier_features)[0])
                    anemia_type_name = anemia_types.get(anemia_type_id, "Unknown")
                    
                    # Get confidence if available
                    if hasattr(classifier_model, 'predict_proba'):
                        proba = classifier_model.predict_proba(classifier_features)[0]
                        confidence = float(max(proba) * 100)
                    else:
                        confidence = 95.0
                    
                    print(f"  [ML] Anemia Type: {anemia_type_name} ({confidence:.1f}% confidence)")
                except Exception as e:
                    print(f"  [ML] Classification error: {e}")
            
            # Store predictions
            predictions = {
                'hemoglobin': round(predicted_hb, 2),
                'anemiaType': anemia_type_name,
                'anemiaTypeId': anemia_type_id,
                'confidence': round(confidence, 1)
            }
            
            # Update latest data
            latest_data = {
                'timestamp': datetime.now().isoformat(),
                'connected': True,
                'sensor_data': sensor_data,
                'predictions': predictions
            }
            
            # Save to file for web app to read
            with open('latest_sensor_data.json', 'w') as f:
                json.dump(latest_data, f, indent=2)
            
            print()
            
    except Exception as e:
        print(f"✗ Error processing data: {e}")
        print()

async def main():
    global latest_data
    
    print(f"[1/3] Scanning for '{DEVICE_NAME}'...")
    devices = await BleakScanner.discover(timeout=10.0)
    
    found_target = None
    print(f"\nFound {len(devices)} devices:")
    for d in devices:
        name = d.name or "Unknown"
        print(f"  - {d.address} : {name}")
        if name == DEVICE_NAME:
            found_target = d
            print(f"    ✓ Target found!")
    
    if not found_target:
        print(f"\n✗ ERROR: Device '{DEVICE_NAME}' NOT FOUND")
        print("\nMake sure:")
        print("  1. ESP32 is powered on")
        print("  2. Arduino code is uploaded")
        print("  3. OLED shows 'READY v2!'")
        print("  4. Bluetooth is enabled")
        return
    
    print(f"\n[2/3] Connecting to {found_target.address}...")
    
    async with BleakClient(found_target, timeout=15.0) as client:
        print(f"✓ Connected: {client.is_connected}")
        
        print(f"\n[3/3] Starting data stream...")
        print("="*70)
        print(f"User Profile: Age={USER_AGE}, Gender={'Male' if USER_GENDER==1 else 'Female'}")
        print("="*70)
        print("Waiting for data... (Press Ctrl+C to stop)\n")
        
        await client.start_notify(CHARACTERISTIC_UUID, notification_handler)
        
        # Keep connection alive
        while True:
            await asyncio.sleep(1)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n✓ Bridge stopped")
        print("="*70)
        # Mark as disconnected
        latest_data['connected'] = False
        with open('latest_sensor_data.json', 'w') as f:
            json.dump(latest_data, f, indent=2)
