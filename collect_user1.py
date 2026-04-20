"""
Automated data collection for User1
"""

import asyncio
import pandas as pd
import os
from datetime import datetime
from bleak import BleakClient, BleakScanner

# User 1 Information
ACTUAL_HB = 12.0
USER_AGE = 52
USER_GENDER = 1  # 1 = Male
USER_NAME = "user1"
SAMPLES_TO_COLLECT = 30

DEVICE_NAME = "ESP32-HEALTH"
CHARACTERISTIC_UUID = "abcd1234-5678-1234-5678-abcdef123456"

print("="*70)
print("HemaPulse AI - Training Data Collection")
print("="*70)
print(f"\nUser: {USER_NAME}")
print(f"Actual Hb: {ACTUAL_HB} g/dL")
print(f"Age: {USER_AGE}, Gender: {'Male' if USER_GENDER == 1 else 'Female'}")
print(f"Collecting {SAMPLES_TO_COLLECT} samples...")
print("="*70)
print("\nPlease place finger on sensor and keep it steady!")
print()

collected_samples = []

async def notification_handler(sender, data):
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
                    'user_name': USER_NAME,
                    'actual_hb': ACTUAL_HB,
                    'age': USER_AGE,
                    'gender': USER_GENDER,
                    'hr': hr,
                    'spo2': spo2,
                    'temp': temp,
                    'raw_red': raw_red,
                    'raw_ir': raw_ir,
                    'timestamp': datetime.now().isoformat()
                }
                collected_samples.append(sample)
                
                print(f"[{len(collected_samples)}/{SAMPLES_TO_COLLECT}] "
                      f"HR:{hr:.0f} SpO2:{spo2:.0f}% Red:{raw_red:.0f} IR:{raw_ir:.0f}")
                
    except Exception as e:
        print(f"Error: {e}")

async def collect_data():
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

def save_data():
    print("="*70)
    print("Saving Data")
    print("="*70)
    
    df = pd.DataFrame(collected_samples)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"ml_training/user_data_{USER_NAME}_{timestamp}.csv"
    
    df.to_csv(filename, index=False)
    print(f"\n✓ Saved to: {filename}")
    
    master_file = "ml_training/collected_training_data.csv"
    
    if os.path.exists(master_file):
        existing_df = pd.read_csv(master_file)
        combined_df = pd.concat([existing_df, df], ignore_index=True)
        combined_df.to_csv(master_file, index=False)
        print(f"✓ Appended to master file: {master_file}")
        print(f"  Total samples in master: {len(combined_df)}")
        print(f"  Unique users: {combined_df['user_name'].nunique()}")
    else:
        df.to_csv(master_file, index=False)
        print(f"✓ Created master file: {master_file}")
    
    print("\n" + "="*70)
    print("✓ DATA COLLECTION COMPLETE!")
    print("="*70)
    print(f"\nCollected {len(df)} samples from {USER_NAME}")
    print(f"Actual Hb: {ACTUAL_HB} g/dL")
    print("\nNext steps:")
    print("1. Collect data from more people with different Hb values")
    print("2. Run: python retrain_model.py")
    print("3. The model will learn from real user data!")
    print("="*70)

async def main():
    success = await collect_data()
    
    if success and len(collected_samples) >= SAMPLES_TO_COLLECT:
        save_data()
    else:
        print("\n✗ Failed to collect enough samples")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n✗ Collection cancelled")
        if collected_samples:
            print(f"Collected {len(collected_samples)} samples before cancellation")
            save_anyway = input("Save collected data? (y/n): ")
            if save_anyway.lower() == 'y':
                save_data()
    except Exception as e:
        print(f"\n✗ Error: {e}")
