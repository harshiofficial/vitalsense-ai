"""
HEMOGLOBIN PREDICTION MODEL v3 — Full Red/IR Feature Set
Uses the complete PPG dataset features now that ESP32 sends raw Red/IR values
Expected improvement: R² > 0.85 (vs v2's 0.769)
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor, ExtraTreesRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score, mean_squared_error
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
import joblib
import warnings
warnings.filterwarnings('ignore')

print("=" * 70)
print("HEMOGLOBIN PREDICTION MODEL v3 — Full Red/IR Feature Set")
print("=" * 70)

# ═══════════════════════════════════════════════════════════════════════
# 1. LOAD DATASET
# ═══════════════════════════════════════════════════════════════════════

print("\n[1] Loading Real PPG Dataset...")
dataset_path = r"dataset\Hemoglobin Photoplethysmography Dataset\Final Dataset Hb PPG.csv"
df = pd.read_csv(dataset_path)

print(f"    ✓ Loaded {len(df)} clinical samples")
print(f"    Hemoglobin range: {df['Hemoglobin (g/dL)'].min():.1f} — {df['Hemoglobin (g/dL)'].max():.1f} g/dL")

# ═══════════════════════════════════════════════════════════════════════
# 2. FEATURE ENGINEERING — Full PPG Feature Set
# ═══════════════════════════════════════════════════════════════════════

print("\n[2] Engineering Full PPG Feature Set...")

df['Gender_Num'] = (df['Gender'] == 'Male').astype(int)

# Core PPG features (what ESP32 now sends!)
df['Red'] = df['Red (a.u)']
df['IR'] = df['Infra Red (a.u)']
df['Ratio_Red_IR'] = df['Red'] / df['IR']
df['Perfusion_Index'] = (df['IR'] / df['Red']) * 100.0

# Derived SpO2 (Beer-Lambert approximation)
df['SpO2_derived'] = 110 - 25 * df['Ratio_Red_IR']
df['SpO2_derived'] = df['SpO2_derived'].clip(85, 100)

# Log-transformed intensities (reduce skew)
df['Log_Red'] = np.log1p(df['Red'])
df['Log_IR'] = np.log1p(df['IR'])

# Interaction features
df['Red_IR_Product'] = df['Red'] * df['IR']
df['Red_IR_Diff'] = df['Red'] - df['IR']
df['Age_Red'] = df['Age (year)'] * df['Red'] / 100000  # Scaled
df['Age_IR'] = df['Age (year)'] * df['IR'] / 100000
df['Gender_Red'] = df['Gender_Num'] * df['Red'] / 100000
df['Age_SpO2'] = df['Age (year)'] * df['SpO2_derived']

print(f"    ✓ Red range: {df['Red'].min():.0f} — {df['Red'].max():.0f}")
print(f"    ✓ IR range: {df['IR'].min():.0f} — {df['IR'].max():.0f}")
print(f"    ✓ Ratio range: {df['Ratio_Red_IR'].min():.3f} — {df['Ratio_Red_IR'].max():.3f}")

# ═══════════════════════════════════════════════════════════════════════
# 3. FEATURE SETS
# ═══════════════════════════════════════════════════════════════════════

# Full feature set (all available from ESP32 v2)
feature_cols_full = [
    'Red', 'IR', 'Ratio_Red_IR', 'Perfusion_Index',
    'SpO2_derived', 'Log_Red', 'Log_IR',
    'Red_IR_Product', 'Red_IR_Diff',
    'Age (year)', 'Gender_Num',
    'Age_Red', 'Age_IR', 'Gender_Red', 'Age_SpO2'
]

X = df[feature_cols_full]
y = df['Hemoglobin (g/dL)']

print(f"\n[3] Features ({len(feature_cols_full)}): Red, IR, Ratio, Perfusion, SpO2, Age, Gender + interactions")

# ═══════════════════════════════════════════════════════════════════════
# 4. TRAIN-TEST SPLIT
# ═══════════════════════════════════════════════════════════════════════

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

print(f"    Train: {len(X_train)} | Test: {len(X_test)}")

# ═══════════════════════════════════════════════════════════════════════
# 5. MODEL TRAINING
# ═══════════════════════════════════════════════════════════════════════

print(f"\n[4] Training Models...")

models = {
    'Ridge': Pipeline([
        ('scaler', StandardScaler()),
        ('model', Ridge(alpha=10.0))
    ]),
    'Random Forest': RandomForestRegressor(
        n_estimators=300, max_depth=20, min_samples_split=2,
        min_samples_leaf=1, random_state=42, n_jobs=-1
    ),
    'Gradient Boosting': GradientBoostingRegressor(
        n_estimators=300, max_depth=6, learning_rate=0.05,
        min_samples_split=3, subsample=0.8, random_state=42
    ),
    'Extra Trees': ExtraTreesRegressor(
        n_estimators=300, max_depth=20, min_samples_split=2,
        random_state=42, n_jobs=-1
    )
}

results = {}

for name, model in models.items():
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    r2 = r2_score(y_test, y_pred)
    mae = mean_absolute_error(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    
    cv_scores = cross_val_score(model, X, y, cv=5, scoring='r2')
    
    results[name] = {
        'model': model,
        'r2': r2,
        'mae': mae,
        'rmse': rmse,
        'cv_mean': cv_scores.mean(),
        'cv_std': cv_scores.std()
    }
    
    print(f"    {name:20s} | R²={r2:.3f} | MAE={mae:.2f} g/dL | RMSE={rmse:.2f} | CV R²={cv_scores.mean():.3f}")

# ═══════════════════════════════════════════════════════════════════════
# 6. SELECT BEST & SAVE
# ═══════════════════════════════════════════════════════════════════════

best_name = max(results, key=lambda x: results[x]['r2'])
best = results[best_name]

print(f"\n[5] ✓ Best Model: {best_name}")
print(f"    R² Score: {best['r2']:.3f}")
print(f"    MAE: {best['mae']:.2f} g/dL")
print(f"    RMSE: {best['rmse']:.2f} g/dL")
print(f"    Cross-Val R²: {best['cv_mean']:.3f} ± {best['cv_std']:.3f}")

# Retrain on full dataset
best['model'].fit(X, y)

joblib.dump(best['model'], 'hemoglobin_model.pkl')
print(f"\n    ✓ Saved: hemoglobin_model.pkl")

metadata = {
    'model_name': best_name,
    'r2_score': best['r2'],
    'mae': best['mae'],
    'rmse': best['rmse'],
    'cv_r2': best['cv_mean'],
    'features': feature_cols_full,
    'feature_names_readable': [
        'Red', 'IR', 'Red/IR Ratio', 'Perfusion Index', 'SpO2',
        'Log(Red)', 'Log(IR)', 'Red×IR', 'Red-IR',
        'Age', 'Gender', 'Age×Red', 'Age×IR', 'Gender×Red', 'Age×SpO2'
    ],
    'dataset': 'Final Dataset Hb PPG.csv',
    'dataset_size': len(df),
    'version': 'v3_full_red_ir'
}
joblib.dump(metadata, 'hemoglobin_metadata.pkl')
print(f"    ✓ Saved: hemoglobin_metadata.pkl")

# ═══════════════════════════════════════════════════════════════════════
# 7. FEATURE IMPORTANCE (if applicable)
# ═══════════════════════════════════════════════════════════════════════

if hasattr(best['model'], 'feature_importances_'):
    print(f"\n[6] Feature Importance (Top 10):")
    importances = best['model'].feature_importances_
    indices = np.argsort(importances)[::-1][:10]
    for i, idx in enumerate(indices, 1):
        print(f"    {i:2d}. {feature_cols_full[idx]:20s} {importances[idx]:.3f}")
elif hasattr(best['model'], 'named_steps') and hasattr(best['model'].named_steps['model'], 'feature_importances_'):
    print(f"\n[6] Feature Importance (Top 10):")
    importances = best['model'].named_steps['model'].feature_importances_
    indices = np.argsort(importances)[::-1][:10]
    for i, idx in enumerate(indices, 1):
        print(f"    {i:2d}. {feature_cols_full[idx]:20s} {importances[idx]:.3f}")

# ═══════════════════════════════════════════════════════════════════════
# 8. SUMMARY
# ═══════════════════════════════════════════════════════════════════════

print(f"\n{'=' * 70}")
print("HEMOGLOBIN MODEL v3 COMPLETE")
print(f"{'=' * 70}")
print(f"  Model:    {best_name}")
print(f"  R² Score: {best['r2']:.3f} (v2 was 0.769)")
print(f"  MAE:      {best['mae']:.2f} g/dL")
print(f"  Features: {len(feature_cols_full)} (Red, IR, Perfusion, Ratio, Age, Gender + interactions)")
print(f"  Dataset:  {len(df)} real clinical samples")
print(f"{'=' * 70}")

# Test prediction
print(f"\n  Sample Prediction:")
sample = X.iloc[0:1]
pred = best['model'].predict(sample)[0]
actual = y.iloc[0]
print(f"    Red={sample['Red'].values[0]:.0f}, IR={sample['IR'].values[0]:.0f}, Age={sample['Age (year)'].values[0]}")
print(f"    Predicted: {pred:.2f} g/dL | Actual: {actual:.1f} g/dL | Error: {abs(pred-actual):.2f}")
