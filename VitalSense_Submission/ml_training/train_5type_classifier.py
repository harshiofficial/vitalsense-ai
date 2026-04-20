"""
5-TYPE ANEMIA CLASSIFICATION - Synthetic Dataset & ML Training
Types: 1=Iron Deficiency, 2=B12/Folate Deficiency, 3=Hemolytic, 4=Aplastic, 5=Anemia of Chronic Disease
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
import warnings
warnings.filterwarnings('ignore')

np.random.seed(42)

print("=" * 70)
print("5-TYPE ANEMIA CLASSIFICATION - MAX30100 SENSOR DATA")
print("=" * 70)

# ═══════════════════════════════════════════════════════════════════════
# 1. CREATE SYNTHETIC DATASET FOR 5 ANEMIA TYPES
# ═══════════════════════════════════════════════════════════════════════

print("\n[1] Generating 5-Type Anemia Dataset...")

"""
5 Anemia Types:
1. Iron Deficiency Anemia (IDA) - Microcytic, low MCV
2. Vitamin B12/Folate Deficiency - Macrocytic, high MCV  
3. Hemolytic Anemia - High bilirubin, normal MCV, high HR
4. Aplastic Anemia - Pancytopenia, low all counts
5. Anemia of Chronic Disease (ACD) - Normocytic, normal MCV, inflammation

MAX30100 Features:
- Red Intensity (660nm) - Oxyhemoglobin absorption
- IR Intensity (880nm) - Deoxyhemoglobin absorption  
- Perfusion Index - Blood flow quality
- Heart Rate - Tachycardia in severe anemia
- SpO2 - May be normal even with anemia
- Temperature - Fever in hemolytic/ACD
"""

n_samples_per_class = 200  # 200 samples per type = 1000 total
anemia_types = {
    1: 'Iron Deficiency',
    2: 'B12/Folate Deficiency', 
    3: 'Hemolytic',
    4: 'Aplastic',
    5: 'Chronic Disease'
}

data_list = []

for type_id, type_name in anemia_types.items():
    for i in range(n_samples_per_class):
        # Base parameters vary by anemia type
        if type_id == 1:  # Iron Deficiency
            # Microcytic: Low MCV, low perfusion, pale skin
            hb = np.random.normal(9.5, 1.0)   # Tighter range
            mcv = np.random.normal(70, 5)     # Very Low MCV (<80)
            red_int = np.random.normal(50000, 5000)
            ir_int = np.random.normal(45000, 4000)
            hr = np.random.normal(82, 8)
            temp = np.random.normal(36.5, 0.2)
            perfusion = np.random.normal(75, 10)
            
        elif type_id == 2:  # B12/Folate Deficiency
            # Macrocytic: High MCV
            hb = np.random.normal(9.0, 1.5)
            mcv = np.random.normal(110, 8)    # Very High MCV (>100)
            red_int = np.random.normal(38000, 4000)
            ir_int = np.random.normal(40000, 4000)
            hr = np.random.normal(78, 8)
            temp = np.random.normal(36.4, 0.3)
            perfusion = np.random.normal(95, 8)
            
        elif type_id == 3:  # Hemolytic Anemia
            # High HR, Fever, High Perfusion
            hb = np.random.normal(8.0, 1.5)
            mcv = np.random.normal(90, 5)     # Normal MCV
            red_int = np.random.normal(35000, 5000)
            ir_int = np.random.normal(38000, 5000)
            hr = np.random.normal(115, 10)    # Very High HR
            temp = np.random.normal(37.8, 0.5) # Distinct Fever
            perfusion = np.random.normal(120, 15) # High Perfusion
            
        elif type_id == 4:  # Aplastic Anemia
            # Critical low values
            hb = np.random.normal(6.5, 1.2)   # Critical Low
            mcv = np.random.normal(88, 5)
            red_int = np.random.normal(25000, 4000)
            ir_int = np.random.normal(25000, 4000)
            hr = np.random.normal(100, 10)
            temp = np.random.normal(37.5, 0.5)
            perfusion = np.random.normal(50, 10) # Very Low Perfusion
            
        elif type_id == 5:  # Anemia of Chronic Disease
            # Mild anemia, normal MCV
            hb = np.random.normal(10.5, 1.0)
            mcv = np.random.normal(85, 4)
            red_int = np.random.normal(42000, 5000)
            ir_int = np.random.normal(41000, 5000)
            hr = np.random.normal(85, 8)
            temp = np.random.normal(37.2, 0.3)
            perfusion = np.random.normal(85, 10)
        
        # Clip values to realistic ranges
        hb = np.clip(hb, 5.0, 18.0)
        mcv = np.clip(mcv, 60, 120)
        red_int = np.clip(red_int, 15000, 65000)
        ir_int = np.clip(ir_int, 12000, 60000)
        hr = np.clip(hr, 50, 140)
        temp = np.clip(temp, 35.5, 39.0)
        perfusion = np.clip(perfusion, 40, 150)
        
        # Calculate derived features
        ratio_red_ir = red_int / ir_int
        spo2 = 100 - 5 * ratio_red_ir + np.random.normal(0, 2)
        spo2 = np.clip(spo2, 85, 100)
        
        # Gender and age
        gender = np.random.choice(['M', 'F'])
        age = np.random.randint(18, 80)
        
        data_list.append({
            'Red_Intensity': int(red_int),
            'IR_Intensity': int(ir_int),
            'Perfusion_Index': perfusion,
            'Ratio_Red_IR': ratio_red_ir,
            'Heart_Rate': hr,
            'SpO2': spo2,
            'Temperature': temp,
            'MCV': mcv,
            'Hemoglobin': hb,
            'Gender': 1 if gender == 'M' else 0,
            'Age': age,
            'Anemia_Type': type_id,
            'Anemia_Name': type_name
        })

df = pd.DataFrame(data_list)
print(f"    ✓ Generated {len(df)} samples")
print(f"    ✓ Classes: {df['Anemia_Type'].value_counts().sort_index().to_dict()}")

# Save dataset
df.to_csv('anemia_5types_dataset.csv', index=False)
print(f"    ✓ Saved: anemia_5types_dataset.csv")

# ═══════════════════════════════════════════════════════════════════════
# 2. EXPLORATORY ANALYSIS
# ═══════════════════════════════════════════════════════════════════════

print("\n[2] Dataset Analysis...")

print("\n    Hemoglobin by Type:")
print(df.groupby('Anemia_Name')['Hemoglobin'].describe()[['mean', 'std']])

print("\n    Heart Rate by Type:")
print(df.groupby('Anemia_Name')['Heart_Rate'].describe()[['mean', 'std']])

# ═══════════════════════════════════════════════════════════════════════
# 3. FEATURE PREPARATION
# ═══════════════════════════════════════════════════════════════════════

print("\n[3] Preparing Features...")

# Features available from MAX30100 + basic demographics
feature_cols = [
    'Red_Intensity',      # MAX30100 direct
    'IR_Intensity',       # MAX30100 direct
    'Perfusion_Index',    # Calculated from MAX30100
    'Ratio_Red_IR',       # Calculated from MAX30100
    'Heart_Rate',         # From MAX30100 PPG
    'SpO2',               # Calculated from MAX30100
    'Temperature',        # DHT11 sensor
    'Gender',             # User input
    'Age'                 # User input
]

X = df[feature_cols]
y = df['Anemia_Type']

print(f"    Features: {feature_cols}")

# ═══════════════════════════════════════════════════════════════════════
# 4. TRAIN-TEST SPLIT
# ═══════════════════════════════════════════════════════════════════════

print("\n[4] Splitting Data...")

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print(f"    Train: {len(X_train)} samples")
print(f"    Test:  {len(X_test)} samples")
print(f"    Class distribution (train): {np.bincount(y_train)}")

# ═══════════════════════════════════════════════════════════════════════
# 5. MODEL TRAINING
# ═══════════════════════════════════════════════════════════════════════

print("\n[5] Training Classification Models...")

models = {
    'Logistic Regression': LogisticRegression(max_iter=1000, random_state=42),
    'Random Forest': RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        min_samples_split=5,
        random_state=42,
        class_weight='balanced'
    ),
    'Gradient Boosting': GradientBoostingClassifier(
        n_estimators=100,
        max_depth=5,
        learning_rate=0.1,
        random_state=42
    ),
    'SVM': SVC(kernel='rbf', C=10, gamma='scale', class_weight='balanced', probability=True)
}

results = {}

for name, model in models.items():
    print(f"\n    Training {name}...")
    
    if name in ['Logistic Regression', 'SVM']:
        pipeline = Pipeline([
            ('scaler', StandardScaler()),
            ('model', model)
        ])
    else:
        pipeline = Pipeline([
            ('model', model)
        ])
    
    # Train
    pipeline.fit(X_train, y_train)
    
    # Predict
    y_pred = pipeline.predict(X_test)
    
    # Metrics
    acc = accuracy_score(y_test, y_pred)
    
    results[name] = {
        'pipeline': pipeline,
        'accuracy': acc,
        'predictions': y_pred,
        'report': classification_report(y_test, y_pred, target_names=list(anemia_types.values()))
    }
    
    print(f"      Accuracy: {acc:.1%}")

# ═══════════════════════════════════════════════════════════════════════
# 6. SELECT BEST MODEL
# ═══════════════════════════════════════════════════════════════════════

print("\n[6] Model Comparison:")
print("-" * 60)
print(f"{'Model':<20} {'Accuracy':<15}")
print("-" * 60)

for name, res in results.items():
    print(f"{name:<20} {res['accuracy']:<15.1%}")

best_name = max(results, key=lambda x: results[x]['accuracy'])
best_model = results[best_name]['pipeline']
best_acc = results[best_name]['accuracy']

print("-" * 60)
print(f"\n✓ BEST MODEL: {best_name}")
print(f"  Accuracy: {best_acc:.1%}")

print(f"\nClassification Report:\n")
print(results[best_name]['report'])

# ═══════════════════════════════════════════════════════════════════════
# 7. CONFUSION MATRIX
# ═══════════════════════════════════════════════════════════════════════

print("\n[7] Creating Visualizations...")

fig, axes = plt.subplots(2, 2, figsize=(16, 12))

# 1. Confusion Matrix
ax = axes[0, 0]
cm = confusion_matrix(y_test, results[best_name]['predictions'])
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=ax,
            xticklabels=[anemia_types[i] for i in range(1, 6)],
            yticklabels=[anemia_types[i] for i in range(1, 6)])
ax.set_title(f'Confusion Matrix - {best_name}')
ax.set_xlabel('Predicted')
ax.set_ylabel('Actual')

# 2. Feature Importance
ax = axes[0, 1]
if hasattr(best_model.named_steps['model'], 'feature_importances_'):
    importances = best_model.named_steps['model'].feature_importances_
    indices = np.argsort(importances)[::-1]
    
    colors = ['red' if 'Intensity' in feature_cols[i] else 'gray' for i in indices]
    ax.barh(range(len(indices)), importances[indices], color=colors, alpha=0.7)
    ax.set_yticks(range(len(indices)))
    ax.set_yticklabels([feature_cols[i] for i in indices])
    ax.invert_yaxis()
    ax.set_xlabel('Importance')
    ax.set_title('Feature Importance (Red=MAX30100)')
else:
    ax.text(0.5, 0.5, 'Not available', ha='center', va='center', transform=ax.transAxes)

# 3. Class Distribution
ax = axes[1, 0]
df['Anemia_Name'].value_counts().plot(kind='bar', ax=ax, color='skyblue', edgecolor='black')
ax.set_title('Class Distribution')
ax.set_xlabel('Anemia Type')
ax.set_ylabel('Count')
plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')

# 4. Model Comparison
ax = axes[1, 1]
names = list(results.keys())
accs = [results[n]['accuracy'] for n in names]
colors = ['green' if n == best_name else 'lightgray' for n in names]

ax.bar(range(len(names)), accs, color=colors, alpha=0.8)
ax.set_xticks(range(len(names)))
ax.set_xticklabels(names, rotation=45, ha='right')
ax.set_ylabel('Accuracy')
ax.set_title('Model Comparison')
ax.set_ylim(0, 1)

plt.tight_layout()
plt.savefig('anemia_5types_classification.png', dpi=150, bbox_inches='tight')
print("    ✓ Saved: anemia_5types_classification.png")

# ═══════════════════════════════════════════════════════════════════════
# 8. SAVE MODEL
# ═══════════════════════════════════════════════════════════════════════

print("\n[8] Saving Model...")

# Save Python model
joblib.dump(best_model, 'anemia_5types_model.pkl')
print("    ✓ Saved: anemia_5types_model.pkl")

# Save metadata
metadata = {
    'model_name': best_name,
    'accuracy': best_acc,
    'features': feature_cols,
    'classes': anemia_types
}
joblib.dump(metadata, 'anemia_5types_metadata.pkl')
print("    ✓ Saved: anemia_5types_metadata.pkl")

# ═══════════════════════════════════════════════════════════════════════
# 9. SUMMARY
# ═══════════════════════════════════════════════════════════════════════

print("\n" + "=" * 70)
print("5-TYPE ANEMIA CLASSIFICATION COMPLETE")
print("=" * 70)
print(f"\nModel: {best_name}")
print(f"Accuracy: {best_acc:.1%}")
print(f"\nClasses:")
for i, name in anemia_types.items():
    print(f"  {i}. {name}")
print(f"\nFiles:")
print(f"  - anemia_5types_dataset.csv (1000 samples)")
print(f"  - anemia_5types_model.pkl (Python model)")
print(f"  - anemia_5types_metadata.pkl (Model info)")
print(f"  - anemia_5types_classification.png (charts)")
print("=" * 70)

# Example prediction
print("\nExample:")
sample = X_test.iloc[0]
pred = best_model.predict([sample.values])[0]
actual = y_test.iloc[0]
print(f"  Predicted: {anemia_types[pred]}")
print(f"  Actual: {anemia_types[actual]}")
print(f"  Correct: {'✓' if pred == actual else '✗'}")
