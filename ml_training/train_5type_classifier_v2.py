"""
5-TYPE ANEMIA CLASSIFICATION v2 — Redesigned for Real Sensor Data
Uses ONLY features available from ESP32: SpO2, HR, Hemoglobin (predicted), Activity Level, Gender, Age
Removed: Red/IR intensity (placeholder), Temperature (DHT11 unreliable), MCV (not measurable)
Added: Activity Level from MPU6050 accelerometer (fatigue detection)
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report, accuracy_score
import joblib
import warnings
warnings.filterwarnings('ignore')

np.random.seed(42)

print("=" * 70)
print("5-TYPE ANEMIA CLASSIFICATION v2 — Real Sensor Features Only")
print("=" * 70)

# ═══════════════════════════════════════════════════════════════════════
# 1. GENERATE IMPROVED SYNTHETIC DATASET
# ═══════════════════════════════════════════════════════════════════════

print("\n[1] Generating Dataset with Real Sensor Features...")

"""
Available from ESP32:
  - SpO2 (from MAX30100)
  - Heart Rate (from MAX30100)
  - Predicted Hemoglobin (from our ML model)
  - Activity Level (from MPU6050 accelerometer magnitude)
  - Age (user input)
  - Gender (user input)

Activity Level Scale:
  - 1.0 = stationary/resting (gravity only, ~9.8 m/s²)
  - 1.0–2.0 = light activity (sitting, small movements)
  - 2.0–5.0 = moderate activity (walking, gestures)
  - 5.0+ = high activity (exercise)

Anemia reduces physical capability → lower activity levels
"""

n_per_class = 400  # 400 per type = 2000 total
anemia_types = {
    1: 'Iron Deficiency',
    2: 'B12/Folate Deficiency',
    3: 'Hemolytic',
    4: 'Aplastic',
    5: 'Chronic Disease'
}

data_list = []

for type_id, type_name in anemia_types.items():
    for i in range(n_per_class):
        gender = np.random.choice([0, 1])  # 0=Female, 1=Male
        age = np.random.randint(18, 75)
        
        if type_id == 1:  # Iron Deficiency
            # Most common. Moderate anemia, low SpO2, mild tachycardia.
            # Fatigue → low-moderate activity.
            hb = np.random.normal(9.5, 1.0)
            spo2 = np.random.normal(93, 1.5)
            hr = np.random.normal(88, 8)
            activity = np.random.normal(1.5, 0.4)  # Low activity (fatigued)
            
        elif type_id == 2:  # B12/Folate Deficiency
            # Macrocytic. Neurological symptoms → even lower activity.
            # Slightly better SpO2 than iron deficiency.
            hb = np.random.normal(9.0, 1.2)
            spo2 = np.random.normal(94.5, 1.5)
            hr = np.random.normal(82, 7)
            activity = np.random.normal(1.2, 0.3)  # Very low (neurological fatigue)
            
        elif type_id == 3:  # Hemolytic Anemia
            # Rapid RBC destruction → compensatory high HR, lower SpO2.
            # Moderate activity possible but with tachycardia.
            hb = np.random.normal(8.0, 1.5)
            spo2 = np.random.normal(91, 2.0)
            hr = np.random.normal(110, 10)   # Distinct high HR
            activity = np.random.normal(1.8, 0.5)
            
        elif type_id == 4:  # Aplastic Anemia
            # Severe pancytopenia. Critical values. Very fatigued.
            hb = np.random.normal(6.5, 1.0)
            spo2 = np.random.normal(89, 2.0)
            hr = np.random.normal(100, 10)
            activity = np.random.normal(1.0, 0.2)  # Barely moving
            
        elif type_id == 5:  # Anemia of Chronic Disease
            # Mild-moderate anemia. Relatively stable vitals. 
            # Moderate fatigue due to chronic condition.
            hb = np.random.normal(10.5, 0.8)
            spo2 = np.random.normal(95.5, 1.0)
            hr = np.random.normal(78, 6)
            activity = np.random.normal(2.0, 0.5)
        
        # Clip to realistic
        hb = np.clip(hb, 4.0, 18.0)
        spo2 = np.clip(spo2, 80, 100)
        hr = np.clip(hr, 50, 150)
        activity = np.clip(activity, 0.5, 10.0)
        
        # Add slight age effect (older → lower activity, slightly lower Hb)
        hb -= (age - 40) * 0.01
        activity *= max(0.7, 1.0 - (age - 40) * 0.005)
        
        # Gender effect (Males tend to have slightly higher Hb)
        if gender == 1:
            hb += 0.5
        
        data_list.append({
            'SpO2': spo2,
            'HeartRate': hr,
            'Hemoglobin': hb,
            'Activity': activity,
            'Gender': gender,
            'Age': age,
            'Anemia_Type': type_id
        })

df = pd.DataFrame(data_list)
print(f"    ✓ Generated {len(df)} samples")
print(f"    ✓ Features: SpO2, HeartRate, Hemoglobin, Activity, Gender, Age")

# Feature engineering
df['HR_SpO2_Ratio'] = df['HeartRate'] / df['SpO2']
df['Hb_Activity'] = df['Hemoglobin'] * df['Activity']

print(f"\n    Per-class summary:")
for tid, tname in anemia_types.items():
    subset = df[df['Anemia_Type'] == tid]
    print(f"      {tname:25s}: Hb={subset['Hemoglobin'].mean():.1f}±{subset['Hemoglobin'].std():.1f}, "
          f"HR={subset['HeartRate'].mean():.0f}±{subset['HeartRate'].std():.0f}, "
          f"SpO2={subset['SpO2'].mean():.1f}, "
          f"Activity={subset['Activity'].mean():.1f}")

# Save
df.to_csv('anemia_5types_dataset_v2.csv', index=False)
print(f"    ✓ Saved: anemia_5types_dataset_v2.csv")

# ═══════════════════════════════════════════════════════════════════════
# 2. FEATURE PREPARATION
# ═══════════════════════════════════════════════════════════════════════

print("\n[2] Preparing features...")

feature_cols = ['SpO2', 'HeartRate', 'Hemoglobin', 'Activity', 'Gender', 'Age', 'HR_SpO2_Ratio', 'Hb_Activity']

X = df[feature_cols]
y = df['Anemia_Type']

print(f"    Features ({len(feature_cols)}): {feature_cols}")

# ═══════════════════════════════════════════════════════════════════════
# 3. TRAIN-TEST SPLIT
# ═══════════════════════════════════════════════════════════════════════

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print(f"\n[3] Train: {len(X_train)} | Test: {len(X_test)}")

# ═══════════════════════════════════════════════════════════════════════
# 4. MODEL TRAINING
# ═══════════════════════════════════════════════════════════════════════

print("\n[4] Training Models...")

models = {
    'Logistic Regression': Pipeline([
        ('scaler', StandardScaler()),
        ('model', LogisticRegression(max_iter=2000, C=10, random_state=42))
    ]),
    'Random Forest': RandomForestClassifier(
        n_estimators=300, max_depth=15, min_samples_split=3,
        min_samples_leaf=2, random_state=42, class_weight='balanced'
    ),
    'Gradient Boosting': GradientBoostingClassifier(
        n_estimators=300, max_depth=6, learning_rate=0.1,
        min_samples_split=3, subsample=0.8, random_state=42
    ),
    'SVM': Pipeline([
        ('scaler', StandardScaler()),
        ('model', SVC(kernel='rbf', C=10, gamma='scale', class_weight='balanced', probability=True))
    ])
}

results = {}

for name, model in models.items():
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    
    cv = cross_val_score(model, X, y, cv=5)
    
    results[name] = {'model': model, 'accuracy': acc, 'cv_mean': cv.mean(), 'cv_std': cv.std(), 'predictions': y_pred}
    
    print(f"    {name:22s} | Acc={acc:.1%} | CV={cv.mean():.1%} ± {cv.std():.1%}")

# ═══════════════════════════════════════════════════════════════════════
# 5. SELECT BEST MODEL
# ═══════════════════════════════════════════════════════════════════════

best_name = max(results, key=lambda x: results[x]['accuracy'])
best = results[best_name]

print(f"\n[5] Best Model: {best_name}")
print(f"    Accuracy: {best['accuracy']:.1%}")
print(f"    Cross-Val: {best['cv_mean']:.1%} ± {best['cv_std']:.1%}")

print(f"\n    Classification Report:")
print(classification_report(y_test, best['predictions'], target_names=list(anemia_types.values())))

# ═══════════════════════════════════════════════════════════════════════
# 6. SAVE MODEL
# ═══════════════════════════════════════════════════════════════════════

print("[6] Saving Model...")

# Retrain on full dataset for maximum accuracy
best['model'].fit(X, y)

joblib.dump(best['model'], 'anemia_5types_model.pkl')
print(f"    ✓ Saved: anemia_5types_model.pkl ({best_name})")

metadata = {
    'model_name': best_name,
    'accuracy': best['accuracy'],
    'cv_accuracy': best['cv_mean'],
    'features': feature_cols,
    'feature_names_readable': ['SpO2', 'Heart Rate', 'Hemoglobin', 'Activity Level', 'Gender', 'Age', 'HR/SpO2 Ratio', 'Hb×Activity'],
    'classes': anemia_types,
    'version': 'v2_real_sensors'
}
joblib.dump(metadata, 'anemia_5types_metadata.pkl')
print(f"    ✓ Saved: anemia_5types_metadata.pkl")

# ═══════════════════════════════════════════════════════════════════════
# 7. SUMMARY
# ═══════════════════════════════════════════════════════════════════════

print(f"\n{'=' * 70}")
print("5-TYPE ANEMIA CLASSIFIER v2 COMPLETE")
print(f"{'=' * 70}")
print(f"  Model:    {best_name}")
print(f"  Accuracy: {best['accuracy']:.1%}")
print(f"  CV:       {best['cv_mean']:.1%}")
print(f"  Features: {metadata['feature_names_readable']}")
print(f"\n  Classes:")
for i, name in anemia_types.items():
    print(f"    {i}. {name}")
print(f"{'=' * 70}")

# Test prediction
sample = X.iloc[0:1]
pred = best['model'].predict(sample)[0]
print(f"\n  Test prediction: {anemia_types[pred]}")
