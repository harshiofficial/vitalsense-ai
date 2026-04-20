"""
Quick Calibration Tool - Calibrate model with your real hemoglobin value
"""
import asyncio
import numpy as np
import joblib
from datetime import datetime
from bleak import BleakClient, BleakScanner
from sklearn.ensemble import GradientBoostingRegressor
import os

# Configuration
DEVICE_NAME = "ESP32-HEALTH"
CHARACTERISTIC_UUID = "abcd1234-5678-1234-5678-abcdef123456"
MODEL_DIR = "ml_training"

print("="*70)
print("VitalSense AI - Quick Calibration Tool")
print("="*70)
print()

# Get user's actual hemoglobin from lab test
print("This tool will calibrate the model with your real hemoglobin value.")
print()
actual_hb = float(input("Enter your actual hemoglobin from lab test (g/dL): "))
age = int(input("Enter your age: "))
gender_input = input("Enter your gender (M/F): ").upper()
gender = 1 if gender_input == 'M' else 0
weight = float(input("Enter your weight (kg): "))
height = float(input("Enter your height (cm): "))

print()
print(f"Actual Hb: {actual_hb} g/dL")
print(f"Age: {age}, Gender: {'Male' if gender==1 else 'Female'}")
print(f"Weight: {weight}kg, Height: {height}cm")
print()

# Calculate user characteristics
bmi = weight / ((height / 100) ** 2)
bsa = np.sqrt((height * weight) / 3600)
age_normalized = (age - 18) / (80 - 18)
weight_normalized = (weight - 45) / (120 - 45)
height_normalized = (height - 145) / (200 - 145)

if bmi < 18.5:
    bmi_category = 0
elif bmi < 25:
    bmi_category = 1
elif bmi < 30:
    bmi_category = 2
else:
    bmi_category = 3

print(f"BMI: {bmi:.1f}, BSA: {bsa:.2f}")
print()

# Collect sensor data
collected_samples = []
target_samples = 30

async def notification_handler(sender, data):
    global collected_samples
    
    try:
        payload = data.decode('utf-8').strip()
        values = [x.strip() for x in payload.split(',')]
        
        if len(values) >= 8:
            hr = float(values[0])
            spo2 = float(values[1])
            temp = float(values[2])
            raw_red = float(values[6])
            raw_ir = float(values[7])
            
            if raw_red > 10000 and raw_ir > 10000 and hr > 40 and hr < 200:
                # Calculate features
                ratio_red_ir = raw_red / raw_ir
                perfusion_index = (raw_ir / raw_red) * 100.0
                spo2_derived = np.clip(110 - 25 * ratio_red_ir, 85, 100)
                log_red = np.log1p(raw_red)
                log_ir = np.log1p(raw_ir)
                red_ir_product = raw_red * raw_ir
                red_ir_diff = raw_red - raw_ir
                red_ir_sum = raw_red + raw_ir
                
                # Interaction features
                age_red = age * raw_red / 100000
                age_ir = age * raw_ir / 100000
                age_ratio = age * ratio_red_ir
                age_spo2 = age * spo2
                
                gender_red = gender * raw_red / 100000
                gender_ir = gender * raw_ir / 100000
                gender_ratio = gender * ratio_red_ir
                
                bmi_red = bmi * raw_red / 100000
                bmi_ir = bmi * raw_ir / 100000
                bmi_spo2 = bmi * spo2
                
                weight_red = weight * raw_red / 100000
                weight_hr = weight * hr / 100
                
                hr_spo2 = hr * spo2 / 100
                temp_hr = temp * hr / 100
                
                bsa_red = bsa * raw_red / 100000
                
                features = [
                    raw_red, raw_ir, hr, spo2, temp,
                    ratio_red_ir, perfusion_index, spo2_derived,
                    log_red, log_ir,
                    red_ir_product, red_ir_diff, red_ir_sum,
                    age, gender, weight, height, bmi,
                    age_normalized, weight_normalized, height_normalized, bmi_category,
                    bsa,
                    age_red, age_ir, age_ratio, age_spo2,
                    gender_red, gender_ir, gender_ratio,
                    bmi_red, bmi_ir, bmi_spo2,
                    weight_red, weight_hr,
                    hr_spo2, temp_hr,
                    bsa_red
                ]
                
                collected_samples.append(features)
                print(f"Collected {len(collected_samples)}/{target_samples} samples (HR: {hr:.0f}, Red: {raw_red:.0f}, IR: {raw_ir:.0f})")
                
    except Exception as e:
        print(f"Error: {e}")

async def collect_data():
    print("Scanning for ESP32...")
    devices = await BleakScanner.discover(timeout=20.0)
    
    found_target = None
    for d in devices:
        if (d.name or "") == DEVICE_NAME:
            found_target = d
            break
    
    if not found_target:
        print(f"✗ Device '{DEVICE_NAME}' not found")
        return False
    
    print(f"✓ Found {found_target.address}")
    print("Connecting...")
    
    async with BleakClient(found_target, timeout=15.0) as client:
        print("✓ Connected")
        print()
        print("Place your finger on the sensor and keep it still...")
        print("Collecting 30 samples (about 30 seconds)...")
        print()
        
        await client.start_notify(CHARACTERISTIC_UUID, notification_handler)
        
        # Wait until we have enough samples
        while len(collected_samples) < target_samples:
            await asyncio.sleep(0.1)
        
        print()
        print(f"✓ Collected {len(collected_samples)} samples")
        
    return True

async def main():
    success = await collect_data()
    
    if not success or len(collected_samples) == 0:
        print("✗ Failed to collect data")
        return
    
    print()
    print("="*70)
    print("Calibrating Model...")
    print("="*70)
    
    # Load existing model and data
    model_path = os.path.join(MODEL_DIR, "hemoglobin_model.pkl")
    metadata_path = os.path.join(MODEL_DIR, "hemoglobin_metadata.pkl")
    
    if os.path.exists(model_path):
        print("Loading existing model...")
        old_model = joblib.load(model_path)
        metadata = joblib.load(metadata_path)
        
        # Get existing training data if available
        X_old = metadata.get('X_train', np.array([]))
        y_old = metadata.get('y_train', np.array([]))
    else:
        X_old = np.array([])
        y_old = np.array([])
    
    # Prepare new data
    X_new = np.array(collected_samples)
    y_new = np.full(len(collected_samples), actual_hb)
    
    # Combine old and new data
    if len(X_old) > 0:
        X_combined = np.vstack([X_old, X_new])
        y_combined = np.concatenate([y_old, y_new])
        print(f"Combined with {len(X_old)} existing samples")
    else:
        X_combined = X_new
        y_combined = y_new
    
    print(f"Total training samples: {len(X_combined)}")
    print()
    
    # Train new model
    print("Training new model...")
    model = GradientBoostingRegressor(
        n_estimators=200,
        learning_rate=0.05,
        max_depth=5,
        random_state=42
    )
    model.fit(X_combined, y_combined)
    
    # Test on new samples
    predictions = model.predict(X_new)
    mae = np.mean(np.abs(predictions - actual_hb))
    
    print(f"✓ Model trained")
    print(f"  Predicted Hb: {np.mean(predictions):.2f} g/dL")
    print(f"  Actual Hb: {actual_hb:.2f} g/dL")
    print(f"  Error: ±{mae:.2f} g/dL")
    print()
    
    # Save model
    os.makedirs(MODEL_DIR, exist_ok=True)
    joblib.dump(model, model_path)
    
    # Save metadata
    metadata = {
        'model_type': 'GradientBoosting_Calibrated',
        'test_mae': mae,
        'n_train_samples': len(X_combined),
        'calibration_date': datetime.now().isoformat(),
        'calibration_hb': actual_hb,
        'user_age': age,
        'user_gender': 'M' if gender == 1 else 'F',
        'user_weight': weight,
        'user_height': height,
        'user_bmi': bmi,
        'X_train': X_combined,
        'y_train': y_combined
    }
    joblib.dump(metadata, metadata_path)
    
    print("✓ Model saved to", model_path)
    print()
    print("="*70)
    print("Calibration Complete!")
    print("="*70)
    print()
    print("Restart the WebSocket server to use the calibrated model:")
    print("  1. Stop the server (Ctrl+C)")
    print("  2. Run: python websocket_server.py")
    print()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\nCalibration cancelled")

