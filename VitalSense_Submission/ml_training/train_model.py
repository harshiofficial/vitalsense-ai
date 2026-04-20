import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score, mean_squared_error
import joblib
import matplotlib.pyplot as plt

# Load processed features
csv_path = "C:\\Users\\Harshita sree\\.gemini\\antigravity\\scratch\\smart_anemia_detection\\ml_training\\processed_features.csv"
df = pd.read_csv(csv_path)

print("=== DATASET INFO ===")
print(f"Total samples: {len(df)}")
print(f"\nFeatures:\n{df.head()}")
print(f"\nData types:\n{df.dtypes}")

# Clean unrealistic SpO2 values (should be 0-100)
print(f"\n=== CLEANING DATA ===")
print(f"Original SpO2 range: {df['Calculated_SpO2'].min():.2f} - {df['Calculated_SpO2'].max():.2f}")
df = df[(df['Calculated_SpO2'] >= 0) & (df['Calculated_SpO2'] <= 100)]
print(f"After filtering (0-100): {len(df)} samples remain")
print(f"New SpO2 range: {df['Calculated_SpO2'].min():.2f} - {df['Calculated_SpO2'].max():.2f}")

# Encode Gender
df['Gender_Encoded'] = df['Gender'].map({'Male': 1, 'Female': 0})

# Features and Target
X = df[['Calculated_SpO2', 'Age', 'Gender_Encoded']]
y = df['Hemoglobin']

print(f"\n=== FEATURE MATRIX ===")
print(f"X shape: {X.shape}")
print(f"y shape: {y.shape}")

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
print(f"\nTrain: {len(X_train)} samples")
print(f"Test: {len(X_test)} samples")

# Train Random Forest
print(f"\n=== TRAINING RANDOM FOREST ===")
rf_model = RandomForestRegressor(
    n_estimators=100,
    max_depth=10,
    min_samples_split=2,
    random_state=42,
    n_jobs=-1
)

rf_model.fit(X_train, y_train)
print("Training complete!")

# Evaluate
y_pred_train = rf_model.predict(X_train)
y_pred_test = rf_model.predict(X_test)

print(f"\n=== EVALUATION ===")
print(f"Train R² Score: {r2_score(y_train, y_pred_train):.4f}")
print(f"Test R² Score: {r2_score(y_test, y_pred_test):.4f}")
print(f"Train MAE: {mean_absolute_error(y_train, y_pred_train):.4f} g/dL")
print(f"Test MAE: {mean_absolute_error(y_test, y_pred_test):.4f} g/dL")
print(f"Train RMSE: {np.sqrt(mean_squared_error(y_train, y_pred_train)):.4f} g/dL")
print(f"Test RMSE: {np.sqrt(mean_squared_error(y_test, y_pred_test)):.4f} g/dL")

# Feature Importance
feature_names = ['SpO2', 'Age', 'Gender']
importances = rf_model.feature_importances_
print(f"\n=== FEATURE IMPORTANCE ===")
for name, imp in zip(feature_names, importances):
    print(f"{name}: {imp:.4f}")

# Save model
model_path = "C:\\Users\\Harshita sree\\.gemini\\antigravity\\scratch\\smart_anemia_detection\\ml_training\\hemoglobin_model.pkl"
joblib.dump(rf_model, model_path)
print(f"\n✓ Model saved to: {model_path}")

# Visualization
plt.figure(figsize=(10, 4))

plt.subplot(1, 2, 1)
plt.scatter(y_test, y_pred_test, alpha=0.6)
plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--', lw=2)
plt.xlabel('Actual Hemoglobin (g/dL)')
plt.ylabel('Predicted Hemoglobin (g/dL)')
plt.title(f'Test Set Predictions (R²={r2_score(y_test, y_pred_test):.3f})')
plt.grid(True, alpha=0.3)

plt.subplot(1, 2, 2)
plt.barh(feature_names, importances)
plt.xlabel('Importance')
plt.title('Feature Importance')
plt.tight_layout()

plot_path = "C:\\Users\\Harshita sree\\.gemini\\antigravity\\scratch\\smart_anemia_detection\\ml_training\\model_evaluation.png"
plt.savefig(plot_path, dpi=150)
print(f"✓ Evaluation plot saved to: {plot_path}")

# Test prediction
print(f"\n=== SAMPLE PREDICTION ===")
sample_spo2 = 95.0
sample_age = 30
sample_gender = 1  # Male
sample_input = np.array([[sample_spo2, sample_age, sample_gender]])
predicted_hb = rf_model.predict(sample_input)[0]
print(f"Input: SpO2={sample_spo2}%, Age={sample_age}, Gender={'Male' if sample_gender==1 else 'Female'}")
print(f"Predicted Hemoglobin: {predicted_hb:.2f} g/dL")
