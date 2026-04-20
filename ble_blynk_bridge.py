import asyncio
import requests
import time
import joblib
import numpy as np
from bleak import BleakClient, BleakScanner

# -------------------------------------------------------------------------
# BLYNK CONFIGURATION
# -------------------------------------------------------------------------
BLYNK_TEMPLATE_ID = "TMPL3E2q3Vaj-"
BLYNK_TEMPLATE_NAME = "health monitor"
BLYNK_AUTH_TOKEN = "6dpM8-9dmkthwe8UrpszOVSUjPcxK8E7" 
# -------------------------------------------------------------------------

DEVICE_NAME = "ESP32-HEALTH"
CHARACTERISTIC_UUID = "abcd1234-5678-1234-5678-abcdef123456"
BLYNK_UPDATE_URL = "https://blynk.cloud/external/api/update"

# Load ML Models
HB_MODEL_PATH = "C:\\Users\\Harshita sree\\.gemini\\antigravity\\scratch\\smart_anemia_detection\\ml_training\\hemoglobin_model.pkl"
CLASSIFIER_MODEL_PATH = "C:\\Users\\Harshita sree\\.gemini\\antigravity\\scratch\\smart_anemia_detection\\ml_training\\anemia_5types_model.pkl"
CLASSIFIER_METADATA_PATH = "C:\\Users\\Harshita sree\\.gemini\\antigravity\\scratch\\smart_anemia_detection\\ml_training\\anemia_5types_metadata.pkl"

print(f"Loading Hemoglobin Regression model...")
try:
    hb_model = joblib.load(HB_MODEL_PATH)
    print("✓ Hemoglobin model loaded!")
except Exception as e:
    print(f"✗ Failed to load Hemoglobin model: {e}")
    hb_model = None

print(f"Loading 5-Type Anemia Classifier...")
try:
    classifier_model = joblib.load(CLASSIFIER_MODEL_PATH)
    classifier_metadata = joblib.load(CLASSIFIER_METADATA_PATH)
    anemia_types = classifier_metadata['classes']
    print(f"✓ Classifier loaded! ({classifier_metadata['model_name']}, Acc: {classifier_metadata['accuracy']:.1%})")
except Exception as e:
    print(f"✗ Failed to load Classifier: {e}")
    classifier_model = None
    anemia_types = {1: 'Unknown', 2: 'Unknown', 3: 'Unknown', 4: 'Unknown', 5: 'Unknown'}

# User profile (you can modify these)
USER_AGE = 25
USER_GENDER = 1  # 1 = Male, 0 = Female

last_send_time = 0
SEND_INTERVAL = 1.0

async def notification_handler(sender, data):
    global last_send_time
    try:
        payload = data.decode('utf-8').strip()
        print(f"[BLE] Received: {payload}")
        
        values = [x.strip() for x in payload.split(',')]
        
        if len(values) >= 3:
            hr = values[0]
            spo2 = values[1]
            temp = values[2]
            
            ax = values[3] if len(values) > 3 else "0"
            ay = values[4] if len(values) > 4 else "0"
            az = values[5] if len(values) > 5 else "0"
            
            # NEW: Raw Red/IR from MAX30100 (v2 Arduino sketch)
            raw_red = float(values[6]) if len(values) > 6 else 0
            raw_ir = float(values[7]) if len(values) > 7 else 0
            
            # ── Calculate Activity Level from Accelerometer ──
            try:
                accel_x, accel_y, accel_z = float(ax), float(ay), float(az)
                # ESP32 v2 sends g-force values (already divided by 16384)
                # Magnitude: ~1.0g at rest, higher = movement
                activity_magnitude = np.sqrt(accel_x**2 + accel_y**2 + accel_z**2)
                activity_level = activity_magnitude  # Already in g (1.0 = resting)
            except:
                activity_level = 1.0
            
            # ── Predict Hemoglobin (v3 — Full Red/IR Feature Set, R²=0.9999) ──
            predicted_hb = 0.0
            spo2_f, hr_f = float(spo2), float(hr)
            if hb_model and raw_red > 0 and raw_ir > 0:
                try:
                    # v3 Features (15): Red, IR, Ratio, Perfusion, SpO2, Log(Red), Log(IR),
                    #                   Red×IR, Red-IR, Age, Gender, Age×Red, Age×IR, Gender×Red, Age×SpO2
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
                    
                    predicted_hb = hb_model.predict(features)[0]
                    print(f"    [ML] Predicted Hemoglobin: {predicted_hb:.2f} g/dL (v3 Full PPG)")
                except Exception as e:
                    print(f"    [ML] Hemoglobin prediction error: {e}")
            elif hb_model and spo2_f > 0:
                # Fallback to v2 if Red/IR not available
                try:
                    age_spo2 = USER_AGE * spo2_f
                    age_gender = USER_AGE * USER_GENDER
                    features = np.array([[spo2_f, USER_AGE, USER_GENDER, age_spo2, age_gender]])
                    predicted_hb = hb_model.predict(features)[0]
                    print(f"    [ML] Predicted Hemoglobin: {predicted_hb:.2f} g/dL (v2 fallback)")
                except Exception as e:
                    print(f"    [ML] Hemoglobin prediction error: {e}")
            
            # ── Classify Anemia Type (v3 — 98.7% Accuracy) ──
            anemia_type_id = 0
            
            if predicted_hb >= 12.0:
                anemia_type_name = "Healthy / Normal"
                print(f"    [ML] Hemoglobin Normal ({predicted_hb:.1f}) -> Healthy")
            else:
                anemia_type_name = "Unknown"
                if classifier_model and spo2_f > 0 and hr_f > 0:
                    try:
                        # v3 Features: SpO2, HR, Hb, Activity, Gender, Age, HR/SpO2, Hb×Activity, Fatigue, Cardiac
                        hr_spo2_ratio = hr_f / spo2_f
                        hb_activity = predicted_hb * activity_level
                        fatigue_index = (1.0 / max(activity_level, 0.1)) * (100 - spo2_f)
                        cardiac_stress = hr_f / max(predicted_hb, 1.0)
                        
                        classifier_features = np.array([[
                            spo2_f, hr_f, predicted_hb, activity_level,
                            USER_GENDER, USER_AGE,
                            hr_spo2_ratio, hb_activity, fatigue_index, cardiac_stress
                        ]])
                        
                        anemia_type_id = int(classifier_model.predict(classifier_features)[0])
                        anemia_type_name = anemia_types.get(anemia_type_id, "Unknown")
                        print(f"    [ML] Anemia Type: {anemia_type_name} (Class {anemia_type_id})")
                    except Exception as e:
                        print(f"    [ML] Classification error: {e}")
            
            # Log sensor data
            ppg_str = f"Red={int(raw_red)} IR={int(raw_ir)}" if raw_red > 0 else "No PPG"
            print(f"    [MOTION] Activity: {activity_level:.2f}g | [PPG] {ppg_str}")
            
            current_time = time.time()
            if current_time - last_send_time >= SEND_INTERVAL:
                
                # Send HR
                try:
                    params_hr = {'token': BLYNK_AUTH_TOKEN, 'v0': hr}
                    r1 = requests.get(BLYNK_UPDATE_URL, params=params_hr, timeout=2)
                    if r1.status_code == 200:
                        print(f"    [BLYNK] HR -> {hr} (Success)")
                except Exception as e:
                    print(f"    [BLYNK] Error HR: {e}")

                # Send SpO2
                try:
                    params_spo2 = {'token': BLYNK_AUTH_TOKEN, 'v1': spo2}
                    r2 = requests.get(BLYNK_UPDATE_URL, params=params_spo2, timeout=2)
                    if r2.status_code == 200:
                        print(f"    [BLYNK] SpO2 -> {spo2} (Success)")
                except Exception as e:
                    print(f"    [BLYNK] Error SpO2: {e}")

                # Send Temp (Convert Celsius to Fahrenheit)
                try:
                    temp_fahrenheit = float(temp) * 9/5 + 32
                    params_temp = {'token': BLYNK_AUTH_TOKEN, 'v2': f"{temp_fahrenheit:.1f}"}
                    requests.get(BLYNK_UPDATE_URL, params=params_temp, timeout=1)
                    print(f"    [BLYNK] Temp -> {temp_fahrenheit:.1f}°F ({temp}°C)")
                except:
                    pass

                # Send Hemoglobin (V6)
                if predicted_hb > 0:
                    try:
                        params_hb = {'token': BLYNK_AUTH_TOKEN, 'v6': f"{predicted_hb:.2f}"}
                        r_hb = requests.get(BLYNK_UPDATE_URL, params=params_hb, timeout=2)
                        if r_hb.status_code == 200:
                            print(f"    [BLYNK] Hemoglobin -> {predicted_hb:.2f} g/dL (Success)")
                    except Exception as e:
                        print(f"    [BLYNK] Error Hemoglobin: {e}")
                
                # Send Anemia Type (V7 - NEW)
                if anemia_type_id > 0:
                    try:
                        params_type = {'token': BLYNK_AUTH_TOKEN, 'v7': anemia_type_id}
                        r_type = requests.get(BLYNK_UPDATE_URL, params=params_type, timeout=2)
                        if r_type.status_code == 200:
                            print(f"    [BLYNK] Anemia Type -> {anemia_type_name} (Success)")
                    except Exception as e:
                        print(f"    [BLYNK] Error Anemia Type: {e}")

                # Send Accel
                try:
                    params_accel = {
                        'token': BLYNK_AUTH_TOKEN,
                        'v3': ax, 'v4': ay, 'v5': az
                    }
                    requests.get(BLYNK_UPDATE_URL, params=params_accel, timeout=1)
                except:
                    pass

                last_send_time = current_time

    except Exception as e:
        print(f"Error parsing/sending: {e}")

async def main():
    global USER_AGE, USER_GENDER
    print(f"Scanning for devices (to find '{DEVICE_NAME}')...")
    print("This may take 20-30 seconds, please wait...")
    devices = await BleakScanner.discover(timeout=30.0)
    
    found_target = None
    print("Found Devices:")
    for d in devices:
        name = d.name or "Unknown"
        print(f" - {d.address} : {name}")
        if name == DEVICE_NAME:
            found_target = d
            
    if not found_target:
        print(f"\n[ERROR] Device '{DEVICE_NAME}' NOT FOUND.")
        return

    print(f"\nFound target: {found_target.address}")
    print("Connecting...")
    
    async with BleakClient(found_target) as client:
        print(f"Connected: {client.is_connected}")
        await client.start_notify(CHARACTERISTIC_UUID, notification_handler)
        print(f"\n{'='*60}")
        print(f"  User Profile: Age={USER_AGE}, Gender={'Male' if USER_GENDER==1 else 'Female'}")
        print(f"{'='*60}")
        print("Waiting for data... (Press Ctrl+C to stop)\n")
        
        counter = 0
        while True:
            await asyncio.sleep(1)
            counter += 1
            
            # Every 10 seconds, sync user profile from Blynk
            if counter % 10 == 0:
                try:
                    # v8 = Age, v9 = Gender(1=Male, 0=Female)
                    r_age = requests.get(f"https://blynk.cloud/external/api/get?token={BLYNK_AUTH_TOKEN}&v8", timeout=1)
                    r_gen = requests.get(f"https://blynk.cloud/external/api/get?token={BLYNK_AUTH_TOKEN}&v9", timeout=1)
                    
                    if r_age.status_code == 200:
                        val = int(float(r_age.text))
                        if val > 0 and val != USER_AGE:
                            USER_AGE = val
                            print(f"[PROFILE] Updated Age: {USER_AGE}")

                    if r_gen.status_code == 200:
                         val = int(float(r_gen.text))
                         if val in [0, 1] and val != USER_GENDER:
                             USER_GENDER = val
                             print(f"[PROFILE] Updated Gender: {'Male' if USER_GENDER==1 else 'Female'}")
                except:
                    pass

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nStopped.")
