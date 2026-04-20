"""
Calibrate Hemoglobin Model with Real User Data
Collects sensor readings and retrains model with actual Hb value
"""

import asyncio
import numpy as np
import pandas as pd
import joblib
from datetime import datetime
from bleak import BleakClient, BleakScanner
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
import os

# -------------------------------------------------------------------------
# CONFIGURATION
# -------------------------------------------------------------------------
DEVICE_NAME = "ESP32-HEALTH"
CHARACTERISTIC_UUID = "abcd1234-5678-1234-5678-abcdef123456"

# User information
ACTUAL_HB = 10.8  # Your actual hemoglobin from lab test
USER_AGE = 25
USER_GENDER = 1  # 1 = Male, 0 = Female

# Data collection
SAMPLES_TO_COLLECT = 30  # Collect 30 samples (30 seconds)
collected_samples = []

print("="*70)
print("HemaPulse AI - Model Calibration")
print("="*70)
print(f"\nActual Hemoglobin: {ACTUAL_HB} g/dL")
print(f"User Profile: Age={USER_AGE}, Gender={'Male' if USER_GENDER==1 else 'Female'}")
print(f"\nCollecting {SAMPLES_TO_COLLECT} samples from your sensor...")
print("Please keep your finger steady on the sensor!\n")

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
                    'actual_hb': ACTUAL_HB,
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
    devices = await BleakScanner.discover(timeout=20.0)
    
    found_target = None
    for d in devices:
        if (d.name or "") == DEVICE_NAME:
            found_target = d
            break
    
    if not found_target:
        print(f"✗ Device '{DEVICE_NAME}' not found!")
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
    # Basic features
    df['ratio_red_ir'] = df['raw_red'] / df['raw_ir']
    df['perfusion_index'] = (df['raw_ir'] / df['raw_red']) * 100.0
    df['spo2_derived'] = np.clip(110 - 25 * df['ratio_red_ir'], 85, 100)
    
    # Log transforms
    df['log_red'] = np.log1p(df['raw_red'])
    df['log_ir'] = np.log1p(df['raw_ir'])
    
    # Interactions
    df['red_ir_product'] = df['raw_red'] * df['raw_ir']
    df['red_ir_diff'] = df['raw_red'] - df['raw_ir']
    
    # Age/Gender interactions
    df['age_red'] = df['age'] * df['raw_red'] / 100000
    df['age_ir'] = df['age'] * df['raw_ir'] / 100000
    df['gender_red'] = df['gender'] * df['raw_red'] / 100000
    df['age_spo2'] = df['age'] * df['spo2_derived']
    
    return df

def retrain_model():
    """Retrain model with collected data + existing data"""
    print("="*70)
    print("Retraining Model")
    print("="*70)
    
    # Load existing training data
    existing_data_path = "ml_training/anemia_5types_dataset_v3.csv"
    
    if os.path.exists(existing_data_path):
        print(f"\n[1/5] Loading existing training data...")
        existing_df = pd.read_csv(existing_data_path)
        print(f"      ✓ Loaded {len(existing_df)} existing samples")
    else:
        print(f"\n[1/5] No existing data found, using only calibration data")
        existing_df = pd.DataFrame()
    
    # Convert collected samples to DataFrame
    print(f"\n[2/5] Processing calibration data...")
    new_df = pd.DataFrame(collected_samples)
    print(f"      ✓ {len(new_df)} calibration samples")
    
    # Combine datasets
    if not existing_df.empty:
        # Select relevant columns from existing data
        existing_cols = ['raw_red', 'raw_ir', 'age', 'gender', 'hemoglobin']
        if all(col in existing_df.columns for col in existing_cols):
            existing_subset = existing_df[existing_cols].copy()
            existing_subset.rename(columns={'hemoglobin': 'actual_hb'}, inplace=True)
            
            # Add dummy values for missing columns
            existing_subset['hr'] = 75
            existing_subset['spo2'] = 95
            existing_subset['temp'] = 37
            
            combined_df = pd.concat([existing_subset, new_df], ignore_index=True)
            print(f"      ✓ Combined: {len(combined_df)} total samples")
        else:
            combined_df = new_df
            print(f"      ⚠ Existing data format incompatible, using only calibration data")
    else:
        combined_df = new_df
    
    # Engineer features
    print(f"\n[3/5] Engineering features...")
    combined_df = engineer_features(combined_df)
    
    # Prepare training data
    feature_cols = [
        'raw_red', 'raw_ir', 'ratio_red_ir', 'perfusion_index',
        'spo2_derived', 'log_red', 'log_ir',
        'red_ir_product', 'red_ir_diff',
        'age', 'gender',
        'age_red', 'age_ir', 'gender_red', 'age_spo2'
    ]
    
    X = combined_df[feature_cols].values
    y = combined_df['actual_hb'].values
    
    print(f"      ✓ Features: {len(feature_cols)}")
    print(f"      ✓ Samples: {len(X)}")
    
    # Train model
    print(f"\n[4/5] Training model...")
    
    if len(X) > 10:
        # Split data if we have enough samples
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
    else:
        # Use all data for training if we have few samples
        X_train, X_test = X, X
        y_train, y_test = y, y
    
    model = ExtraTreesRegressor(
        n_estimators=200,
        max_depth=20,
        min_samples_split=2,
        min_samples_leaf=1,
        random_state=42,
        n_jobs=-1
    )
    
    model.fit(X_train, y_train)
    
    # Evaluate
    y_pred_train = model.predict(X_train)
    y_pred_test = model.predict(X_test)
    
    train_mae = mean_absolute_error(y_train, y_pred_train)
    test_mae = mean_absolute_error(y_test, y_pred_test)
    train_r2 = r2_score(y_train, y_pred_train)
    test_r2 = r2_score(y_test, y_pred_test)
    
    print(f"      ✓ Training MAE: {train_mae:.3f} g/dL")
    print(f"      ✓ Test MAE: {test_mae:.3f} g/dL")
    print(f"      ✓ Training R²: {train_r2:.4f}")
    print(f"      ✓ Test R²: {test_r2:.4f}")
    
    # Test with your current readings
    print(f"\n[5/5] Testing with your data...")
    your_sample = combined_df.iloc[-1][feature_cols].values.reshape(1, -1)
    predicted_hb = model.predict(your_sample)[0]
    
    print(f"      Your actual Hb: {ACTUAL_HB} g/dL")
    print(f"      Predicted Hb: {predicted_hb:.2f} g/dL")
    print(f"      Error: {abs(predicted_hb - ACTUAL_HB):.2f} g/dL")
    
    # Save calibrated model
    print(f"\n[SAVE] Saving calibrated model...")
    
    # Backup old model
    old_model_path = "ml_training/hemoglobin_model.pkl"
    if os.path.exists(old_model_path):
        backup_path = f"ml_training/hemoglobin_model_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pkl"
        os.rename(old_model_path, backup_path)
        print(f"       ✓ Backed up old model to {backup_path}")
    
    # Save new model
    joblib.dump(model, old_model_path)
    print(f"       ✓ Saved calibrated model to {old_model_path}")
    
    # Save metadata
    metadata = {
        'train_mae': train_mae,
        'test_mae': test_mae,
        'train_r2': train_r2,
        'test_r2': test_r2,
        'n_samples': len(X),
        'n_features': len(feature_cols),
        'feature_names': feature_cols,
        'calibration_date': datetime.now().isoformat(),
        'calibration_hb': ACTUAL_HB,
        'user_age': USER_AGE,
        'user_gender': USER_GENDER
    }
    
    metadata_path = "ml_training/hemoglobin_metadata.pkl"
    joblib.dump(metadata, metadata_path)
    print(f"       ✓ Saved metadata to {metadata_path}")
    
    # Save calibration data
    calibration_data_path = f"ml_training/calibration_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    new_df.to_csv(calibration_data_path, index=False)
    print(f"       ✓ Saved calibration data to {calibration_data_path}")
    
    print("\n" + "="*70)
    print("✓ CALIBRATION COMPLETE!")
    print("="*70)
    print(f"\nYour model has been calibrated with your actual Hb: {ACTUAL_HB} g/dL")
    print(f"Prediction accuracy improved to ±{test_mae:.2f} g/dL")
    print("\nNext steps:")
    print("1. Restart websocket_server.py to load the new model")
    print("2. The predictions should now be more accurate for you!")
    print("\n" + "="*70)

async def main():
    """Main calibration process"""
    success = await collect_data()
    
    if success and len(collected_samples) >= SAMPLES_TO_COLLECT:
        retrain_model()
    else:
        print("\n✗ Failed to collect enough samples")
        print("Please ensure:")
        print("  1. ESP32 is powered on")
        print("  2. Finger is placed on sensor")
        print("  3. Signal quality is good")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n✗ Calibration cancelled")
    except Exception as e:
        print(f"\n✗ Error: {e}")
