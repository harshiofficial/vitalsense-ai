import pandas as pd
import numpy as np

base_dir = "C:\\Users\\Harshita sree\\.gemini\\antigravity\\scratch\\smart_anemia_detection\\ml_training\\dataset"
csv_file = None
import os
for root, dirs, files in os.walk(base_dir):
    for f in files:
        if f.endswith(".csv"):
            csv_file = os.path.join(root, f)
            break

if not csv_file:
    print("CSV not found!")
    exit()

print(f"Loading {csv_file}...")
df = pd.read_csv(csv_file)

# Standard SpO2 calculation needs AC/DC
def calc_spo2(red_series, ir_series):
    # DC = Mean
    dc_red = np.mean(red_series)
    dc_ir = np.mean(ir_series)
    
    # AC = Max - Min (Peak to Trough)
    ac_red = np.max(red_series) - np.min(red_series)
    ac_ir = np.max(ir_series) - np.min(ir_series)
    
    # Avoid div/0
    if dc_red == 0 or dc_ir == 0:
        return 0
        
    ratio = (ac_red / dc_red) / (ac_ir / dc_ir)
    
    # Standard approximation: SpO2 = 110 - 25 * R
    spo2 = 110 - 25 * ratio
    return spo2

# Group by unique Hemoglobin value (assumed = Patient)
results = []
grouped = df.groupby('Hemoglobin (g/dL)')

print(f"\nProcessing {len(grouped)} unique Hemoglobin levels (Patients)...")

for hb, group in grouped:
    # Check if enough samples (need > 1 cycle ~ 100 samples)
    count = len(group)
    if count < 10:
        print(f"Warning: Small group for Hb={hb} (n={count})")
        continue
        
    # Get typical Gender/Age from the group
    gender = group['Gender'].iloc[0]
    age = group['Age (year)'].iloc[0]
    
    # Calculate SpO2
    calc_spo2_val = calc_spo2(group['Red (a.u)'], group['Infra Red (a.u)'])
    
    # Store
    results.append({
        'Hemoglobin': hb,
        'Calculated_SpO2': calc_spo2_val,
        'Age': age,
        'Gender': gender,
        'Samples': count
    })

results_df = pd.DataFrame(results)
print("\n--- RESULTS ---")
print(results_df.head())
print("\n--- SpO2 Statistics ---")
print(results_df['Calculated_SpO2'].describe())

# Save to check correlation
output_csv = "C:\\Users\\Harshita sree\\.gemini\\antigravity\\scratch\\smart_anemia_detection\\ml_training\\processed_features.csv"
results_df.to_csv(output_csv, index=False)
print(f"\nSaved processed features to {output_csv}")
