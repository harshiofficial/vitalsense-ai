"""
Retrain Hemoglobin Model with Real User Data
Uses collected data from multiple people to improve accuracy
"""

import pandas as pd
import numpy as np
import joblib
import os
from datetime import datetime
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import mean_absolute_error, r2_score
import matplotlib.pyplot as plt

print("="*70)
print("HemaPulse AI - Model Retraining")
print("="*70)

# -------------------------------------------------------------------------
# LOAD DATA
# -------------------------------------------------------------------------

print("\n[1/6] Loading training data...")

# Load collected real-world data
collected_data_path = "ml_training/collected_training_data.csv"

if not os.path.exists(collected_data_path):
    print(f"\n✗ No collected data found at: {collected_data_path}")
    print("\nPlease run: python collect_training_data.py")
    print("Collect data from multiple people with known Hb values")
    exit(1)

df = pd.read_csv(collected_data_path)

print(f"      ✓ Loaded {len(df)} samples")
print(f"      ✓ Unique users: {df['user_name'].nunique()}")
print(f"      ✓ Hb range: {df['actual_hb'].min():.1f} - {df['actual_hb'].max():.1f} g/dL")

# Show user breakdown
print("\n      User breakdown:")
for user in df['user_name'].unique():
    user_df = df[df['user_name'] == user]
    hb = user_df['actual_hb'].iloc[0]
    count = len(user_df)
    print(f"        • {user}: {count} samples, Hb={hb:.1f} g/dL")

# -------------------------------------------------------------------------
# FEATURE ENGINEERING
# -------------------------------------------------------------------------

print(f"\n[2/6] Engineering features...")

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

# HR/SpO2 interactions
df['hr_spo2_ratio'] = df['hr'] / df['spo2']
df['hr_red'] = df['hr'] * df['raw_red'] / 100000

feature_cols = [
    'raw_red', 'raw_ir', 'ratio_red_ir', 'perfusion_index',
    'spo2_derived', 'log_red', 'log_ir',
    'red_ir_product', 'red_ir_diff',
    'age', 'gender',
    'age_red', 'age_ir', 'gender_red', 'age_spo2',
    'hr', 'spo2', 'hr_spo2_ratio', 'hr_red'
]

print(f"      ✓ Created {len(feature_cols)} features")

# -------------------------------------------------------------------------
# PREPARE DATA
# -------------------------------------------------------------------------

print(f"\n[3/6] Preparing training data...")

X = df[feature_cols].values
y = df['actual_hb'].values

print(f"      ✓ X shape: {X.shape}")
print(f"      ✓ y shape: {y.shape}")

# Split data
if len(df) > 20:
    test_size = 0.2
else:
    test_size = 0.1  # Use more data for training if we have few samples

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=test_size, random_state=42
)

print(f"      ✓ Train: {len(X_train)} samples")
print(f"      ✓ Test: {len(X_test)} samples")

# -------------------------------------------------------------------------
# TRAIN MODEL
# -------------------------------------------------------------------------

print(f"\n[4/6] Training model...")

model = ExtraTreesRegressor(
    n_estimators=200,
    max_depth=20,
    min_samples_split=2,
    min_samples_leaf=1,
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

print(f"      ✓ Model trained")

# -------------------------------------------------------------------------
# EVALUATE
# -------------------------------------------------------------------------

print(f"\n[5/6] Evaluating model...")

# Training performance
y_pred_train = model.predict(X_train)
train_mae = mean_absolute_error(y_train, y_pred_train)
train_r2 = r2_score(y_train, y_pred_train)

# Test performance
y_pred_test = model.predict(X_test)
test_mae = mean_absolute_error(y_test, y_pred_test)
test_r2 = r2_score(y_test, y_pred_test)

# Cross-validation (if enough samples)
if len(X_train) >= 10:
    cv_scores = cross_val_score(model, X_train, y_train, cv=min(5, len(X_train)//2), 
                                 scoring='neg_mean_absolute_error')
    cv_mae = -cv_scores.mean()
else:
    cv_mae = train_mae

print(f"\n      Training Performance:")
print(f"        MAE: {train_mae:.3f} g/dL")
print(f"        R²:  {train_r2:.4f}")

print(f"\n      Test Performance:")
print(f"        MAE: {test_mae:.3f} g/dL")
print(f"        R²:  {test_r2:.4f}")

print(f"\n      Cross-Validation:")
print(f"        MAE: {cv_mae:.3f} g/dL")

# Per-user accuracy
print(f"\n      Per-User Accuracy:")
for user in df['user_name'].unique():
    user_df = df[df['user_name'] == user]
    X_user = user_df[feature_cols].values
    y_user = user_df['actual_hb'].values
    y_pred_user = model.predict(X_user)
    
    user_mae = mean_absolute_error(y_user, y_pred_user)
    user_mean_pred = y_pred_user.mean()
    user_actual = y_user[0]
    
    print(f"        • {user}: Actual={user_actual:.1f}, Predicted={user_mean_pred:.1f}, MAE={user_mae:.2f}")

# -------------------------------------------------------------------------
# SAVE MODEL
# -------------------------------------------------------------------------

print(f"\n[6/6] Saving model...")

# Backup old model
old_model_path = "ml_training/hemoglobin_model.pkl"
if os.path.exists(old_model_path):
    backup_path = f"ml_training/hemoglobin_model_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pkl"
    os.rename(old_model_path, backup_path)
    print(f"      ✓ Backed up old model")

# Save new model
joblib.dump(model, old_model_path)
print(f"      ✓ Saved model to: {old_model_path}")

# Save metadata
metadata = {
    'train_mae': train_mae,
    'test_mae': test_mae,
    'train_r2': train_r2,
    'test_r2': test_r2,
    'cv_mae': cv_mae,
    'n_samples': len(X),
    'n_users': df['user_name'].nunique(),
    'n_features': len(feature_cols),
    'feature_names': feature_cols,
    'training_date': datetime.now().isoformat(),
    'hb_range': [float(df['actual_hb'].min()), float(df['actual_hb'].max())],
    'users': df['user_name'].unique().tolist()
}

metadata_path = "ml_training/hemoglobin_metadata.pkl"
joblib.dump(metadata, metadata_path)
print(f"      ✓ Saved metadata")

# -------------------------------------------------------------------------
# SUMMARY
# -------------------------------------------------------------------------

print("\n" + "="*70)
print("✓ MODEL RETRAINING COMPLETE!")
print("="*70)

print(f"\nModel Performance:")
print(f"  • Test MAE: {test_mae:.3f} g/dL")
print(f"  • Test R²: {test_r2:.4f}")
print(f"  • Trained on {len(X)} samples from {df['user_name'].nunique()} users")

print(f"\nNext Steps:")
print(f"  1. Restart websocket_server.py to load new model")
print(f"  2. Test with all users to verify accuracy")
print(f"  3. Collect more data if accuracy is still low")

print("\n" + "="*70)
