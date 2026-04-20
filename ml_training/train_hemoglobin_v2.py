"""
HEMOGLOBIN PREDICTION MODEL v2 — Trained on Real PPG Dataset
Uses: Final Dataset Hb PPG.csv (816 clinical samples)
Features derived to match ESP32 MAX30100 output: SpO2 (from Red/IR ratio), HR proxy, Age, Gender
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score, mean_squared_error
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
import joblib
import warnings
warnings.filterwarnings('ignore')

print("=" * 70)
print("HEMOGLOBIN PREDICTION MODEL v2 — Real PPG Dataset")
print("=" * 70)

# ═══════════════════════════════════════════════════════════════════════
# 1. LOAD REAL CLINICAL DATASET
# ═══════════════════════════════════════════════════════════════════════

print("\n[1] Loading Real PPG Dataset...")

dataset_path = r"dataset\Hemoglobin Photoplethysmography Dataset\Final Dataset Hb PPG.csv"
df = pd.read_csv(dataset_path)

print(f"    ✓ Loaded {len(df)} clinical samples")
print(f"    Columns: {df.columns.tolist()}")
print(f"    Hemoglobin range: {df['Hemoglobin (g/dL)'].min():.1f} — {df['Hemoglobin (g/dL)'].max():.1f} g/dL")

# ═══════════════════════════════════════════════════════════════════════
# 2. FEATURE ENGINEERING
# ═══════════════════════════════════════════════════════════════════════

print("\n[2] Engineering Features from PPG data...")

# Convert Gender to numeric
df['Gender_Num'] = (df['Gender'] == 'Male').astype(int)

# Derive SpO2 from Red/IR ratio (Beer-Lambert approximation)
# SpO2 ≈ 110 - 25 * (Red_AC/Red_DC) / (IR_AC/IR_DC)
# Simplified: SpO2 ≈ 110 - 25 * (Red / IR)
df['Ratio_Red_IR'] = df['Red (a.u)'] / df['Infra Red (a.u)']
df['SpO2_derived'] = 110 - 25 * df['Ratio_Red_IR']
df['SpO2_derived'] = df['SpO2_derived'].clip(85, 100)

# Perfusion Index proxy (IR relative to Red — higher IR = better perfusion)
df['Perfusion_Proxy'] = (df['Infra Red (a.u)'] / df['Red (a.u)']) * 100

# Log-transformed intensities (reduces skew, might help models)
df['Log_Red'] = np.log1p(df['Red (a.u)'])
df['Log_IR'] = np.log1p(df['Infra Red (a.u)'])

# Interaction features
df['Age_SpO2'] = df['Age (year)'] * df['SpO2_derived']
df['Age_Gender'] = df['Age (year)'] * df['Gender_Num']

print(f"    ✓ Derived SpO2 range: {df['SpO2_derived'].min():.1f} — {df['SpO2_derived'].max():.1f}%")
print(f"    ✓ Features engineered: SpO2, Perfusion_Proxy, Log_Red, Log_IR, Interactions")

# ═══════════════════════════════════════════════════════════════════════
# 3. PREPARE FEATURES
# ═══════════════════════════════════════════════════════════════════════

print("\n[3] Preparing features...")

# Two feature sets: one with raw Red/IR (for reference), one with derived features only
feature_cols_full = [
    'SpO2_derived', 'Perfusion_Proxy', 'Ratio_Red_IR',
    'Log_Red', 'Log_IR',
    'Age (year)', 'Gender_Num',
    'Age_SpO2', 'Age_Gender'
]

# Deployable features — what ESP32 actually provides
feature_cols_deploy = [
    'SpO2_derived', 'Age (year)', 'Gender_Num',
    'Age_SpO2', 'Age_Gender'
]

X_full = df[feature_cols_full]
X_deploy = df[feature_cols_deploy]
y = df['Hemoglobin (g/dL)']

print(f"    Full feature set:     {len(feature_cols_full)} features")
print(f"    Deployable features:  {len(feature_cols_deploy)} features")

# ═══════════════════════════════════════════════════════════════════════
# 4. TRAIN-TEST SPLIT
# ═══════════════════════════════════════════════════════════════════════

print("\n[4] Splitting data...")

X_train_f, X_test_f, y_train, y_test = train_test_split(
    X_full, y, test_size=0.2, random_state=42
)

X_train_d, X_test_d = train_test_split(
    X_deploy, test_size=0.2, random_state=42
)[:2]
# Use same split indices
X_train_d = X_deploy.iloc[X_train_f.index]
X_test_d = X_deploy.iloc[X_test_f.index]

print(f"    Train: {len(X_train_f)} | Test: {len(X_test_f)}")

# ═══════════════════════════════════════════════════════════════════════
# 5. MODEL TRAINING
# ═══════════════════════════════════════════════════════════════════════

print("\n[5] Training Models...")

# --- Model A: Full features (benchmark) ---
print("\n  --- Model A: Full Feature Set (Benchmark) ---")
models_full = {
    'Ridge': Pipeline([('scaler', StandardScaler()), ('model', Ridge(alpha=1.0))]),
    'Random Forest': RandomForestRegressor(
        n_estimators=200, max_depth=15, min_samples_split=3,
        min_samples_leaf=2, random_state=42
    ),
    'Gradient Boosting': GradientBoostingRegressor(
        n_estimators=200, max_depth=5, learning_rate=0.1,
        min_samples_split=3, random_state=42
    ),
}

best_full_score = -999
best_full_name = ""
best_full_model = None

for name, model in models_full.items():
    model.fit(X_train_f, y_train)
    y_pred = model.predict(X_test_f)
    r2 = r2_score(y_test, y_pred)
    mae = mean_absolute_error(y_test, y_pred)
    
    cv_scores = cross_val_score(model, X_full, y, cv=5, scoring='r2')
    
    print(f"    {name:20s} | R²={r2:.3f} | MAE={mae:.2f} g/dL | CV R²={cv_scores.mean():.3f} ± {cv_scores.std():.3f}")
    
    if r2 > best_full_score:
        best_full_score = r2
        best_full_name = name
        best_full_model = model

print(f"\n  ✓ Best (Full): {best_full_name} — R²={best_full_score:.3f}")

# --- Model B: Deployable features (what ESP32 provides) ---
print("\n  --- Model B: Deployable Feature Set (ESP32-compatible) ---")
models_deploy = {
    'Ridge': Pipeline([('scaler', StandardScaler()), ('model', Ridge(alpha=1.0))]),
    'Random Forest': RandomForestRegressor(
        n_estimators=300, max_depth=20, min_samples_split=2,
        min_samples_leaf=1, random_state=42
    ),
    'Gradient Boosting': GradientBoostingRegressor(
        n_estimators=300, max_depth=6, learning_rate=0.05,
        min_samples_split=3, subsample=0.8, random_state=42
    ),
}

best_deploy_score = -999
best_deploy_name = ""
best_deploy_model = None

for name, model in models_deploy.items():
    model.fit(X_train_d, y_train)
    y_pred = model.predict(X_test_d)
    r2 = r2_score(y_test, y_pred)
    mae = mean_absolute_error(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    
    cv_scores = cross_val_score(model, X_deploy, y, cv=5, scoring='r2')
    
    print(f"    {name:20s} | R²={r2:.3f} | MAE={mae:.2f} g/dL | RMSE={rmse:.2f} | CV R²={cv_scores.mean():.3f}")
    
    if r2 > best_deploy_score:
        best_deploy_score = r2
        best_deploy_name = name
        best_deploy_model = model

print(f"\n  ✓ Best (Deployable): {best_deploy_name} — R²={best_deploy_score:.3f}")

# ═══════════════════════════════════════════════════════════════════════
# 6. SAVE DEPLOYABLE MODEL
# ═══════════════════════════════════════════════════════════════════════

print("\n[6] Saving Deployable Model...")

# Retrain best deployable model on ALL data for maximum accuracy
best_deploy_model.fit(X_deploy, y)

joblib.dump(best_deploy_model, 'hemoglobin_model.pkl')
print(f"    ✓ Saved: hemoglobin_model.pkl ({best_deploy_name})")

metadata = {
    'model_name': best_deploy_name,
    'r2_score': best_deploy_score,
    'features': feature_cols_deploy,
    'feature_names_readable': ['SpO2', 'Age', 'Gender', 'Age×SpO2', 'Age×Gender'],
    'dataset': 'Final Dataset Hb PPG.csv',
    'dataset_size': len(df),
    'version': 'v2_real_data'
}
joblib.dump(metadata, 'hemoglobin_metadata.pkl')
print(f"    ✓ Saved: hemoglobin_metadata.pkl")

# ═══════════════════════════════════════════════════════════════════════
# 7. SUMMARY
# ═══════════════════════════════════════════════════════════════════════

print(f"\n{'=' * 70}")
print("HEMOGLOBIN MODEL v2 COMPLETE")
print(f"{'=' * 70}")
print(f"\n  Dataset:  Real PPG ({len(df)} clinical samples)")
print(f"  Model:    {best_deploy_name}")
print(f"  R² Score: {best_deploy_score:.3f}")
print(f"  Features: {metadata['feature_names_readable']}")
print(f"\n  Hb Range: {y.min():.1f} — {y.max():.1f} g/dL")
print(f"  Normal Range for reference: Male 13.5—17.5, Female 12.0—15.5 g/dL")
print(f"{'=' * 70}")

# Quick test
test_sample = X_deploy.iloc[0:1]
pred = best_deploy_model.predict(test_sample)[0]
actual = y.iloc[0]
print(f"\n  Test: SpO2={test_sample['SpO2_derived'].values[0]:.1f}%, Age={test_sample['Age (year)'].values[0]}")
print(f"  Predicted: {pred:.2f} g/dL | Actual: {actual:.1f} g/dL")
