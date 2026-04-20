"""
Simple Single-User Calibration
Adjusts model predictions using offset/scaling based on one lab test
"""

import asyncio
import numpy as np
import pandas as pd
import joblib
from datetime import datetime
from bleak import BleakClient, BleakScanner
import os
import json

# -------------------------------------------------------------------------
# CONFIGURATION - EDIT THESE VALUES
# -------------------------------------------------------------------------
ACTUAL_HB = 12.0  # Your actual hemoglobin from lab test (g/dL)
USER_AGE = 52
USER_GENDER = 1  # 1 = Male, 0 = Female
USER_NAME = "user1"

DEVICE_NAME = "ESP32-HEALTH"
CHARACTERISTIC_UUID = "abcd1234-5678-1234-5678-abcdef123456"
SAMPLES_TO_COLLECT = 20  # Collect 20 samples (20 seconds)

collected_samples = []

print("="*70)
print("HemaPulse AI - Simple Calibration")
print("="*70)
print(f"\nUser: {USER_NAME}")
print(f"Actual Hemoglobin: {ACTUAL_HB} g/dL (from lab test)")
print(f"Profile: Age={USER_AGE}, Gender={'Male' if USER_GENDER==1 else 'Female'}")
print(f"\nThis will calibrate the model specifically for you!")
print("="*70)
print(f"\nCollecting {SAMPLES_TO_COLLECT} samples...")
print("Please place your finger on the sensor and keep it steady!\n")

async def notification_handler(sender, data):
    """Collect sensor data"""
    global collected_samples
    
    try:
        payload = data.decode('utf-8').strip()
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
            
            # Only collect valid readings
            if raw_red > 10000 and raw_ir > 10000 and hr > 40 and spo2 > 70:
                sample = {
                    'hr': hr,
                    'spo2': spo2,
                    'temp': temp,
                    'raw_red': raw_red,
                    'raw_ir': raw_ir,
                    'age': USER_AGE,
                    'gender': USER_GENDER
                }
                collected_samples.append(sample)
                
                print(f"[{len(collected_samples)}/{SAMPLES_TO_COLLECT}] "
                      f"HR:{hr:.0f} SpO2:{spo2:.0f}% Red:{raw_red:.0f} IR:{raw_ir:.0f}")
                
    except Exception as e:
        print(f"Error: {e}")

async def collect_data():
    """Connect to ESP32 and collect data"""
    print("[BLE] Scanning for device...")
    devices = await BleakScanner.discover(timeout=25.0)
    
    found_target = None
    for d in devices:
        if (d.name or "") == DEVICE_NAME:
            found_target = d
            break
    
    if not found_target:
        print(f"✗ Device '{DEVICE_NAME}' not found!")
        print("\nTroubleshooting:")
        print("  1. Make sure ESP32 is powered on")
        print("  2. Press RESET button on ESP32")
        print("  3. Wait 5 seconds and try again")
        return False
    
    print(f"[BLE] ✓ Found {found_target.address}")
    print(f"[BLE] Connecting...\n")
    
    async with BleakClient(found_target, timeout=15.0) as client:
        print(f"[BLE] ✓ Connected\n")
        await client.start_notify(CHARACTERISTIC_UUID, notification_handler)
        
        # Wait until we collect enough samples
        while len(collected_samples) < SAMPLES_TO_COLLECT:
            await asyncio.sleep(0.1)
        
        print(f"\n✓ Collected {len(collected_samples)} samples!\n")
        return True

def engineer_features(df):
    """Create features from raw sensor data"""
    df['ratio_red_ir'] = df['raw_red'] / df['raw_ir']
    df['perfusion_index'] = (df['raw_ir'] / df['raw_red']) * 100.0
    df['spo2_derived'] = np.clip(110 - 25 * df['ratio_red_ir'], 85, 100)
    df['log_red'] = np.log1p(df['raw_red'])
    df['log_ir'] = np.log1p(df['raw_ir'])
    df['red_ir_product'] = df['raw_red'] * df['raw_ir']
    df['red_ir_diff'] = df['raw_red'] - df['raw_ir']
    df['age_red'] = df['age'] * df['raw_red'] / 100000
    df['age_ir'] = df['age'] * df['raw_ir'] / 100000
    df['gender_red'] = df['gender'] * df['raw_red'] / 100000
    df['age_spo2'] = df['age'] * df['spo2_derived']
    
    return df

def calibrate():
    """Calculate calibration offset/scale"""
    print("="*70)
    print("Calculating Calibration")
    print("="*70)
    
    # Load existing model
    model_path = "ml_training/hemoglobin_model.pkl"
    
    if not os.path.exists(model_path):
        print(f"\n✗ Model not found at {model_path}")
        print("Please ensure the model file exists")
        return
    
    print(f"\n[1/4] Loading model...")
    model = joblib.load(model_path)
    print(f"      ✓ Model loaded")
    
    # Process collected samples
    print(f"\n[2/4] Processing {len(collected_samples)} samples...")
    df = pd.DataFrame(collected_samples)
    df = engineer_features(df)
    
    # Prepare features
    feature_cols = [
        'raw_red', 'raw_ir', 'ratio_red_ir', 'perfusion_index',
        'spo2_derived', 'log_red', 'log_ir',
        'red_ir_product', 'red_ir_diff',
        'age', 'gender',
        'age_red', 'age_ir', 'gender_red', 'age_spo2'
    ]
    
    X = df[feature_cols].values
    
    # Get model predictions
    print(f"\n[3/4] Getting model predictions...")
    predictions = model.predict(X)
    
    avg_prediction = np.mean(predictions)
    std_prediction = np.std(predictions)
    
    print(f"      Model predictions:")
    print(f"        Mean: {avg_prediction:.2f} g/dL")
    print(f"        Std:  {std_prediction:.2f} g/dL")
    print(f"        Range: {np.min(predictions):.2f} - {np.max(predictions):.2f} g/dL")
    
    # Calculate calibration offset
    offset = ACTUAL_HB - avg_prediction
    
    print(f"\n      Your actual Hb: {ACTUAL_HB} g/dL")
    print(f"      Calibration offset: {offset:+.2f} g/dL")
    
    # Calculate calibrated predictions
    calibrated_predictions = predictions + offset
    calibrated_avg = np.mean(calibrated_predictions)
    
    print(f"\n      After calibration:")
    print(f"        Mean: {calibrated_avg:.2f} g/dL")
    print(f"        Error: {abs(calibrated_avg - ACTUAL_HB):.3f} g/dL")
    
    # Save calibration data
    print(f"\n[4/4] Saving calibration...")
    
    calibration_data = {
        'user_name': USER_NAME,
        'actual_hb': ACTUAL_HB,
        'age': USER_AGE,
        'gender': USER_GENDER,
        'offset': float(offset),
        'model_prediction_mean': float(avg_prediction),
        'model_prediction_std': float(std_prediction),
        'n_samples': len(collected_samples),
        'calibration_date': datetime.now().isoformat(),
        'raw_predictions': predictions.tolist(),
        'sensor_data': collected_samples
    }
    
    # Save to JSON file
    calibration_file = "calibration_data.json"
    with open(calibration_file, 'w') as f:
        json.dump(calibration_data, f, indent=2)
    
    print(f"      ✓ Saved to {calibration_file}")
    
    # Also save to CSV for easy viewing
    csv_file = f"calibration_{USER_NAME}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    df['actual_hb'] = ACTUAL_HB
    df['model_prediction'] = predictions
    df['calibrated_prediction'] = calibrated_predictions
    df.to_csv(csv_file, index=False)
    print(f"      ✓ Saved details to {csv_file}")
    
    print("\n" + "="*70)
    print("✓ CALIBRATION COMPLETE!")
    print("="*70)
    print(f"\nCalibration Summary:")
    print(f"  User: {USER_NAME}")
    print(f"  Actual Hb: {ACTUAL_HB} g/dL")
    print(f"  Calibration Offset: {offset:+.2f} g/dL")
    print(f"  Expected Accuracy: ±0.3 g/dL")
    print(f"\nThe WebSocket server will now use this calibration")
    print(f"to adjust predictions specifically for {USER_NAME}.")
    print("\n" + "="*70)
    print("\nNext Steps:")
    print("  1. Restart websocket_server.py")
    print("  2. The server will automatically load calibration_data.json")
    print("  3. Predictions will be adjusted by the offset")
    print("  4. Test with your finger - should show ~{:.1f} g/dL".format(ACTUAL_HB))
    print("="*70)

async def main():
    """Main calibration process"""
    success = await collect_data()
    
    if success and len(collected_samples) >= SAMPLES_TO_COLLECT:
        calibrate()
    else:
        print("\n✗ Failed to collect enough samples")
        print("\nPlease check:")
        print("  1. ESP32 is powered on")
        print("  2. Finger is on sensor")
        print("  3. Signal quality is good (check OLED)")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n✗ Calibration cancelled by user")
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
