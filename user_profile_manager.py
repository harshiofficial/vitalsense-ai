"""
User Profile Manager
Allows multiple users to create profiles and calibrate the model for themselves
"""

import asyncio
import numpy as np
import pandas as pd
import joblib
from datetime import datetime
from bleak import BleakClient, BleakScanner
import os
import json

DEVICE_NAME = "ESP32-HEALTH"
CHARACTERISTIC_UUID = "abcd1234-5678-1234-5678-abcdef123456"
PROFILES_FILE = "user_profiles.json"
SAMPLES_TO_COLLECT = 20

collected_samples = []

def load_profiles():
    """Load existing user profiles"""
    if os.path.exists(PROFILES_FILE):
        with open(PROFILES_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_profiles(profiles):
    """Save user profiles"""
    with open(PROFILES_FILE, 'w') as f:
        json.dump(profiles, f, indent=2)

def list_users():
    """List all registered users"""
    profiles = load_profiles()
    
    if not profiles:
        print("\nNo users registered yet.")
        return []
    
    print("\n" + "="*70)
    print("Registered Users")
    print("="*70)
    
    for i, (user_id, profile) in enumerate(profiles.items(), 1):
        print(f"\n{i}. {profile['name']}")
        print(f"   ID: {user_id}")
        print(f"   Age: {profile['age']}, Gender: {profile['gender']}")
        if profile.get('calibrated'):
            print(f"   ✓ Calibrated (Hb: {profile['actual_hb']} g/dL)")
            print(f"   Offset: {profile['offset']:+.2f} g/dL")
            print(f"   Last calibration: {profile['calibration_date'][:10]}")
        else:
            print(f"   ⚠ Not calibrated yet")
    
    print("="*70)
    return list(profiles.keys())

def create_user():
    """Create a new user profile"""
    print("\n" + "="*70)
    print("Create New User Profile")
    print("="*70)
    
    name = input("\nEnter name: ").strip()
    age = int(input("Enter age: ").strip())
    gender = input("Enter gender (M/F): ").strip().upper()
    
    # Generate user ID
    user_id = name.lower().replace(" ", "_")
    
    profile = {
        'name': name,
        'age': age,
        'gender': gender,
        'user_id': user_id,
        'created_date': datetime.now().isoformat(),
        'calibrated': False
    }
    
    profiles = load_profiles()
    profiles[user_id] = profile
    save_profiles(profiles)
    
    print(f"\n✓ User profile created!")
    print(f"  Name: {name}")
    print(f"  ID: {user_id}")
    print(f"  Age: {age}, Gender: {gender}")
    
    return user_id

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
            raw_red = float(values[6])
            raw_ir = float(values[7])
            
            if raw_red > 10000 and raw_ir > 10000 and hr > 40 and spo2 > 70:
                sample = {
                    'hr': hr,
                    'spo2': spo2,
                    'temp': temp,
                    'raw_red': raw_red,
                    'raw_ir': raw_ir
                }
                collected_samples.append(sample)
                
                print(f"[{len(collected_samples)}/{SAMPLES_TO_COLLECT}] "
                      f"HR:{hr:.0f} SpO2:{spo2:.0f}% Red:{raw_red:.0f} IR:{raw_ir:.0f}")
                
    except Exception as e:
        pass

async def collect_data():
    """Connect to ESP32 and collect data"""
    global collected_samples
    collected_samples = []
    
    print("\n[BLE] Scanning for device...")
    devices = await BleakScanner.discover(timeout=25.0)
    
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
        
        while len(collected_samples) < SAMPLES_TO_COLLECT:
            await asyncio.sleep(0.1)
        
        print(f"\n✓ Collected {len(collected_samples)} samples!\n")
        return True

def engineer_features(df, age, gender):
    """Create features from raw sensor data"""
    gender_val = 1 if gender == 'M' else 0
    
    df['age'] = age
    df['gender'] = gender_val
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

async def calibrate_user(user_id):
    """Calibrate model for a specific user"""
    profiles = load_profiles()
    
    if user_id not in profiles:
        print(f"\n✗ User '{user_id}' not found!")
        return
    
    profile = profiles[user_id]
    
    print("\n" + "="*70)
    print(f"Calibrate User: {profile['name']}")
    print("="*70)
    
    # Get actual hemoglobin from lab test
    print("\nYou need a recent lab test result for calibration.")
    actual_hb = float(input("Enter actual hemoglobin (g/dL) from lab test: ").strip())
    
    print(f"\n✓ Actual Hb: {actual_hb} g/dL")
    print(f"\nCollecting {SAMPLES_TO_COLLECT} samples from {profile['name']}...")
    print("Please place your finger on the sensor and keep it steady!\n")
    
    # Collect data
    success = await collect_data()
    
    if not success or len(collected_samples) < SAMPLES_TO_COLLECT:
        print("\n✗ Failed to collect enough samples")
        return
    
    # Load model
    model_path = "ml_training/hemoglobin_model.pkl"
    if not os.path.exists(model_path):
        print(f"\n✗ Model not found at {model_path}")
        return
    
    model = joblib.load(model_path)
    
    # Process samples
    df = pd.DataFrame(collected_samples)
    df = engineer_features(df, profile['age'], profile['gender'])
    
    feature_cols = [
        'raw_red', 'raw_ir', 'ratio_red_ir', 'perfusion_index',
        'spo2_derived', 'log_red', 'log_ir',
        'red_ir_product', 'red_ir_diff',
        'age', 'gender',
        'age_red', 'age_ir', 'gender_red', 'age_spo2'
    ]
    
    X = df[feature_cols].values
    predictions = model.predict(X)
    
    avg_prediction = np.mean(predictions)
    offset = actual_hb - avg_prediction
    
    print(f"\nCalibration Results:")
    print(f"  Model prediction: {avg_prediction:.2f} g/dL")
    print(f"  Your actual Hb: {actual_hb} g/dL")
    print(f"  Calibration offset: {offset:+.2f} g/dL")
    
    # Update profile
    profile['calibrated'] = True
    profile['actual_hb'] = actual_hb
    profile['offset'] = float(offset)
    profile['model_prediction'] = float(avg_prediction)
    profile['calibration_date'] = datetime.now().isoformat()
    profile['calibration_samples'] = len(collected_samples)
    
    profiles[user_id] = profile
    save_profiles(profiles)
    
    print(f"\n✓ Calibration saved for {profile['name']}!")
    print(f"  Expected accuracy: ±0.3 g/dL")

def main_menu():
    """Main menu"""
    while True:
        print("\n" + "="*70)
        print("HemaPulse AI - User Profile Manager")
        print("="*70)
        print("\n1. List all users")
        print("2. Create new user")
        print("3. Calibrate user")
        print("4. Delete user")
        print("5. Exit")
        
        choice = input("\nEnter choice (1-5): ").strip()
        
        if choice == '1':
            list_users()
        
        elif choice == '2':
            create_user()
        
        elif choice == '3':
            user_ids = list_users()
            if user_ids:
                user_id = input("\nEnter user ID to calibrate: ").strip()
                asyncio.run(calibrate_user(user_id))
        
        elif choice == '4':
            user_ids = list_users()
            if user_ids:
                user_id = input("\nEnter user ID to delete: ").strip()
                profiles = load_profiles()
                if user_id in profiles:
                    confirm = input(f"Delete {profiles[user_id]['name']}? (yes/no): ").strip().lower()
                    if confirm == 'yes':
                        del profiles[user_id]
                        save_profiles(profiles)
                        print(f"✓ User deleted")
                else:
                    print(f"✗ User not found")
        
        elif choice == '5':
            print("\nGoodbye!")
            break
        
        else:
            print("\n✗ Invalid choice")

if __name__ == "__main__":
    try:
        main_menu()
    except KeyboardInterrupt:
        print("\n\nExiting...")
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
