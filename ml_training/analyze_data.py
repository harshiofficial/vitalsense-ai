import pandas as pd
import matplotlib.pyplot as plt
import os

# Find the csv again
base_dir = "C:\\Users\\Harshita sree\\.gemini\\antigravity\\scratch\\smart_anemia_detection\\ml_training\\dataset"
csv_file = None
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

print("\n--- Data Summary ---")
print(df.info())
print("\n--- Unique Hemoglobin Values (Patients?) ---")
print(df['Hemoglobin (g/dL)'].value_counts())

# Check variance of Red/IR for a specific Hemoglobin value
# to see if it's a signal
sample_hb = df['Hemoglobin (g/dL)'].unique()[0]
subset = df[df['Hemoglobin (g/dL)'] == sample_hb].head(200)

print(f"\n--- Variation in first 200 rows for Hb = {sample_hb} ---")
print(subset[['Red (a.u)', 'Infra Red (a.u)']].describe())

# Save a plot to visual check signal
plt.figure()
plt.plot(subset['Red (a.u)'], label='Red')
plt.plot(subset['Infra Red (a.u)'], label='IR')
plt.title(f"PPG Signal Snippet (Hb={sample_hb})")
plt.legend()
plt.savefig("ppg_check.png")
print("\nSaved ppg_check.png")
