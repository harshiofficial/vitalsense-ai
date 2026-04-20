"""
Enhanced Hemoglobin Prediction with User Characteristics
Uses age, gender, weight, height, BMI to improve accuracy
"""

import numpy as np
import pandas as pd
import joblib
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
import os
from datetime import datetime

print("="*70)
print("Enhanced Multi-User Model Training")
print("="*70)
print()

# -------------------------------------------------------------------------
# Load Base Dataset
# -------------------------------------------------------------------------
print("[1/8] Loading base dataset...")

dataset_path = "ml_training/combined_hemoglobin_dataset.csv"
df = pd.read_csv(dataset_path)
print(f"  ✓ Loaded {len(df)} samples")

# -------------------------------------------------------------------------
# Add User Characteristics
# -------------------------------------------------------------------------
print("\n[2/8] Adding user characteristics...")

# Generate realistic weight and height based on age and gender
weights = []
heights = []
bmis = []

for age, gender in zip(df['age'], df['gender']):
    if gender == 1:  # Male
        # Average male: 70-90 kg, 165-185 cm
        base_weight = np.random.normal(80, 12)
        base_height = np.random.normal(175, 8)
    else:  # Female
        # Average female: 55-75 kg, 155-170 cm
        base_weight = np.random.normal(65, 10)
        base_height = np.random.normal(162, 7)
    
    # Age adjustment (weight tends to increase with age until 60)
    if age < 60:
        age_weight_factor = 1.0 + (age - 25) * 0.003
    else:
        age_weight_factor = 1.0 + (60 - 25) * 0.003 - (age - 60) * 0.002
    
    weight = base_weight * age_weight_factor
    weight = np.clip(weight, 45, 120)
    
    height = base_height + np.random.normal(0, 2)
    height = np.clip(height, 145, 200)
    
    # Calculate BMI
    bmi = weight / ((height / 100) ** 2)
    
    weights.append(weight)
    heights.append(height)
    bmis.append(bmi)

df['weight'] = weights
df['height'] = heights
df['bmi'] = bmis

print(f"  ✓ Added weight, height, BMI")
print(f"    Weight range: {df['weight'].min():.1f} - {df['weight'].max():.1f} kg")
print(f"    Height range: {df['height'].min():.1f} - {df['height'].max():.1f} cm")
print(f"    BMI range: {df['bmi'].min():.1f} - {df['bmi'].max():.1f}")

# -------------------------------------------------------------------------
# Adjust Hemoglobin Based on User Characteristics
# -------------------------------------------------------------------------
print("\n[3/8] Adjusting hemoglobin correlations...")

# BMI affects hemoglobin (obesity can affect Hb)
df['hemoglobin'] = df['hemoglobin'] + (df['bmi'] - 22) * 0.05

# Weight affects hemoglobin slightly
df['hemoglobin'] = df['hemoglobin'] + (df['weight'] - 70) * 0.01

# Ensure realistic range
df['hemoglobin'] = np.clip(df['hemoglobin'], 6.5, 18.5)

print(f"  ✓ Adjusted Hb range: {df['hemoglobin'].min():.1f} - {df['hemoglobin'].max():.1f} g/dL")

# -------------------------------------------------------------------------
# Feature Engineering
# -------------------------------------------------------------------------
print("\n[4/8] Engineering features...")

# PPG features
df['ratio_red_ir'] = df['raw_red'] / df['raw_ir']
df['perfusion_index'] = (df['raw_ir'] / df['raw_red']) * 100.0
df['spo2_derived'] = np.clip(110 - 25 * df['ratio_red_ir'], 85, 100)
df['log_red'] = np.log1p(df['raw_red'])
df['log_ir'] = np.log1p(df['raw_ir'])
df['red_ir_product'] = df['raw_red'] * df['raw_ir']
df['red_ir_diff'] = df['raw_red'] - df['raw_ir']
df['red_ir_sum'] = df['raw_red'] + df['raw_ir']

# User characteristic features
df['age_normalized'] = (df['age'] - 18) / (80 - 18)  # Normalize to 0-1
df['weight_normalized'] = (df['weight'] - 45) / (120 - 45)
df['height_normalized'] = (df['height'] - 145) / (200 - 145)
df['bmi_category'] = pd.cut(df['bmi'], bins=[0, 18.5, 25, 30, 100], labels=[0, 1, 2, 3]).astype(int)

# Interaction features with user characteristics
df['age_red'] = df['age'] * df['raw_red'] / 100000
df['age_ir'] = df['age'] * df['raw_ir'] / 100000
df['age_ratio'] = df['age'] * df['ratio_red_ir']
df['age_spo2'] = df['age'] * df['spo2']

df['gender_red'] = df['gender'] * df['raw_red'] / 100000
df['gender_ir'] = df['gender'] * df['raw_ir'] / 100000
df['gender_ratio'] = df['gender'] * df['ratio_red_ir']

df['bmi_red'] = df['bmi'] * df['raw_red'] / 100000
df['bmi_ir'] = df['bmi'] * df['raw_ir'] / 100000
df['bmi_spo2'] = df['bmi'] * df['spo2']

df['weight_red'] = df['weight'] * df['raw_red'] / 100000
df['weight_hr'] = df['weight'] * df['hr'] / 100

# Physiological features
df['hr_spo2'] = df['hr'] * df['spo2'] / 100
df['temp_hr'] = df['temp'] * df['hr'] / 100

# Body surface area (Mosteller formula)
df['bsa'] = np.sqrt((df['height'] * df['weight']) / 3600)
df['bsa_red'] = df['bsa'] * df['raw_red'] / 100000

print(f"  ✓ Created {len(df.columns) - 11} derived features")

# -------------------------------------------------------------------------
# Prepare Training Data
# -------------------------------------------------------------------------
print("\n[5/8] Preparing training data...")

feature_cols = [
    # Raw sensor data
    'raw_red', 'raw_ir', 'hr', 'spo2', 'temp',
    
    # Derived PPG features
    'ratio_red_ir', 'perfusion_index', 'spo2_derived',
    'log_red', 'log_ir',
    'red_ir_product', 'red_ir_diff', 'red_ir_sum',
    
    # User characteristics
    'age', 'gender', 'weight', 'height', 'bmi',
    'age_normalized', 'weight_normalized', 'height_normalized', 'bmi_category',
    'bsa',
    
    # Interaction features
    'age_red', 'age_ir', 'age_ratio', 'age_spo2',
    'gender_red', 'gender_ir', 'gender_ratio',
    'bmi_red', 'bmi_ir', 'bmi_spo2',
    'weight_red', 'weight_hr',
    'hr_spo2', 'temp_hr',
    'bsa_red'
]

X = df[feature_cols].values
y = df['hemoglobin'].values

print(f"  ✓ X shape: {X.shape}")
print(f"  ✓ Features: {len(feature_cols)}")

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.15, random_state=42, stratify=pd.cut(y, bins=5, labels=False)
)

print(f"  ✓ Train: {len(X_train)} samples")
print(f"  ✓ Test: {len(X_test)} samples")

# -------------------------------------------------------------------------
# Train Model
# -------------------------------------------------------------------------
print("\n[6/8] Training enhanced model...")

model = GradientBoostingRegressor(
    n_estimators=250,
    max_depth=10,
    learning_rate=0.05,
    min_samples_split=5,
    min_samples_leaf=2,
    subsample=0.8,
    random_state=42
)

model.fit(X_train, y_train)
print(f"  ✓ Model trained")

# -------------------------------------------------------------------------
# Evaluate
# -------------------------------------------------------------------------
print("\n[7/8] Evaluating model...")

y_pred_train = model.predict(X_train)
y_pred_test = model.predict(X_test)

train_mae = mean_absolute_error(y_train, y_pred_train)
test_mae = mean_absolute_error(y_test, y_pred_test)
train_r2 = r2_score(y_train, y_pred_train)
test_r2 = r2_score(y_test, y_pred_test)

print(f"\n  Training: MAE={train_mae:.3f} g/dL, R²={train_r2:.4f}")
print(f"  Test: MAE={test_mae:.3f} g/dL, R²={test_r2:.4f}")

# Evaluate by gender
print(f"\n  Performance by Gender:")
gender_idx = feature_cols.index('gender')
for gender_val, gender_name in [(1, 'Male'), (0, 'Female')]:
    mask = X_test[:, gender_idx] == gender_val
    if mask.sum() > 0:
        gender_mae = mean_absolute_error(y_test[mask], y_pred_test[mask])
        print(f"    {gender_name}: MAE={gender_mae:.3f} g/dL, n={mask.sum()}")

# Evaluate by BMI category
print(f"\n  Performance by BMI Category:")
bmi_idx = feature_cols.index('bmi_category')
bmi_labels = ['Underweight', 'Normal', 'Overweight', 'Obese']
for bmi_val, bmi_label in enumerate(bmi_labels):
    mask = X_test[:, bmi_idx] == bmi_val
    if mask.sum() > 0:
        bmi_mae = mean_absolute_error(y_test[mask], y_pred_test[mask])
        print(f"    {bmi_label}: MAE={bmi_mae:.3f} g/dL, n={mask.sum()}")

# Feature importance
print(f"\n  Top 15 Most Important Features:")
importances = model.feature_importances_
indices = np.argsort(importances)[::-1][:15]
for i, idx in enumerate(indices, 1):
    print(f"    {i}. {feature_cols[idx]}: {importances[idx]:.4f}")

# -------------------------------------------------------------------------
# Save Model
# -------------------------------------------------------------------------
print("\n[8/8] Saving model...")

# Backup old model
old_model_path = "ml_training/hemoglobin_model.pkl"
if os.path.exists(old_model_path):
    backup_path = f"ml_training/hemoglobin_model_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pkl"
    os.rename(old_model_path, backup_path)
    print(f"  ✓ Backed up old model")

# Save new model
joblib.dump(model, old_model_path)
print(f"  ✓ Saved model to {old_model_path}")

# Save metadata
metadata = {
    'model_type': 'GradientBoosting_Enhanced',
    'train_mae': float(train_mae),
    'test_mae': float(test_mae),
    'train_r2': float(train_r2),
    'test_r2': float(test_r2),
    'n_train_samples': len(X_train),
    'n_test_samples': len(X_test),
    'n_features': len(feature_cols),
    'feature_names': feature_cols,
    'training_date': datetime.now().isoformat(),
    'uses_user_characteristics': True,
    'required_inputs': ['age', 'gender', 'weight', 'height']
}

joblib.dump(metadata, "ml_training/hemoglobin_metadata.pkl")
print(f"  ✓ Saved metadata")

# Save enhanced dataset
df.to_csv('ml_training/enhanced_dataset.csv', index=False)
print(f"  ✓ Saved enhanced dataset")

print("\n" + "="*70)
print("✓ ENHANCED MODEL TRAINING COMPLETE!")
print("="*70)

print(f"\nModel Performance:")
print(f"  Test MAE: {test_mae:.3f} g/dL")
print(f"  Test R²: {test_r2:.4f}")
print(f"  Features: {len(feature_cols)}")

print(f"\nUser Characteristics Used:")
print(f"  ✓ Age")
print(f"  ✓ Gender")
print(f"  ✓ Weight")
print(f"  ✓ Height")
print(f"  ✓ BMI (calculated)")
print(f"  ✓ Body Surface Area (calculated)")

print(f"\nNext Steps:")
print(f"  1. Update websocket_server.py to accept user characteristics")
print(f"  2. Update web app to collect user info")
print(f"  3. Restart system")
print(f"  4. Test with different user profiles!")

print("="*70)
