"""
Train a Random Forest wildfire risk classifier.
Generates synthetic training data and saves the model as wildfire_model.joblib.
Run during Docker build or manually for retraining.
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import joblib

np.random.seed(42)
N = 5000

# Synthetic sensor data
data = pd.DataFrame({
    "temperature": np.concatenate([
        np.random.normal(28, 5, N // 2),       # Normal conditions
        np.random.normal(48, 8, N // 2),        # Fire-risk conditions
    ]),
    "humidity": np.concatenate([
        np.random.normal(60, 15, N // 2),       # Normal: high humidity
        np.random.normal(18, 8, N // 2),        # Fire-risk: low humidity
    ]),
    "co2": np.concatenate([
        np.random.normal(400, 100, N // 2),     # Normal CO₂
        np.random.normal(1200, 400, N // 2),    # Elevated CO₂
    ]),
    "wind_speed": np.concatenate([
        np.random.normal(10, 5, N // 2),        # Calm
        np.random.normal(25, 10, N // 2),       # Windy
    ]),
})

# Labels: 0 = safe, 1 = fire risk
data["label"] = np.concatenate([
    np.zeros(N // 2, dtype=int),
    np.ones(N // 2, dtype=int),
])

# Add noise: some "normal" readings that actually become fires
noise_idx = np.random.choice(range(N // 2), size=N // 10, replace=False)
data.loc[noise_idx, "label"] = 1

# Clip values to realistic ranges
data["temperature"] = data["temperature"].clip(-10, 80)
data["humidity"] = data["humidity"].clip(0, 100)
data["co2"] = data["co2"].clip(100, 5000)
data["wind_speed"] = data["wind_speed"].clip(0, 100)

# Train
X = data[["temperature", "humidity", "co2", "wind_speed"]]
y = data["label"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

model = RandomForestClassifier(
    n_estimators=100,
    max_depth=10,
    min_samples_split=5,
    random_state=42,
    n_jobs=-1,
)
model.fit(X_train, y_train)

# Evaluate
y_pred = model.predict(X_test)
print("=== Wildfire Model Training Report ===")
print(classification_report(y_test, y_pred, target_names=["Safe", "Fire Risk"]))

# Feature importance
for name, importance in zip(X.columns, model.feature_importances_):
    print(f"  {name:15s}: {importance:.4f}")

# Save
MODEL_PATH = "wildfire_model.joblib"
joblib.dump(model, MODEL_PATH)
print(f"\nModel saved to {MODEL_PATH}")
