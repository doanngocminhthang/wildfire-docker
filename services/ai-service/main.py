"""
AI/ML Inference Service for wildfire fire risk prediction.
Loads a pre-trained Random Forest model and serves predictions via REST.
"""

import logging
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
from fastapi import FastAPI
from pydantic import BaseModel, Field

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODEL_PATH = Path("wildfire_model.joblib")

app = FastAPI(
    title="Wildfire AI Inference Service",
    version="1.0.0",
    description="ML-based fire risk prediction from sensor data",
)

# Load model on startup
model = None


@app.on_event("startup")
def load_model():
    global model
    if MODEL_PATH.exists():
        model = joblib.load(MODEL_PATH)
        logger.info(f"Model loaded from {MODEL_PATH}")
    else:
        logger.error(f"Model file not found: {MODEL_PATH}")


class SensorInput(BaseModel):
    temperature: float = Field(..., description="Temperature in °C")
    humidity: float = Field(..., description="Humidity in %")
    co2: float = Field(400.0, description="CO₂ in ppm")
    wind_speed: float = Field(5.0, description="Wind speed in km/h")


class PredictionOutput(BaseModel):
    fire_risk_probability: float
    fire_risk_label: str
    alert: bool
    model_version: str = "rf-v1.0"
    timestamp: str


@app.post("/predict", response_model=PredictionOutput)
def predict(data: SensorInput):
    """Predict fire risk from sensor readings."""
    if model is None:
        return PredictionOutput(
            fire_risk_probability=0.0,
            fire_risk_label="unknown",
            alert=False,
            timestamp=datetime.now(timezone.utc).isoformat(),
        )

    features = np.array([[data.temperature, data.humidity, data.co2, data.wind_speed]])
    proba = float(model.predict_proba(features)[0, 1])

    if proba >= 0.8:
        label = "critical"
    elif proba >= 0.6:
        label = "high"
    elif proba >= 0.4:
        label = "medium"
    elif proba >= 0.2:
        label = "low"
    else:
        label = "safe"

    alert = proba >= 0.6

    logger.info(
        f"Prediction: temp={data.temperature}, humidity={data.humidity}, "
        f"co2={data.co2}, wind={data.wind_speed} → {label} ({proba:.3f})"
    )

    return PredictionOutput(
        fire_risk_probability=round(proba, 4),
        fire_risk_label=label,
        alert=alert,
        timestamp=datetime.now(timezone.utc).isoformat(),
    )


class BatchInput(BaseModel):
    readings: list[SensorInput]


@app.post("/predict/batch")
def predict_batch(data: BatchInput):
    """Batch prediction for multiple sensor readings."""
    results = []
    for reading in data.readings:
        results.append(predict(reading))
    return {"predictions": results, "count": len(results)}


@app.get("/health")
def health():
    return {
        "status": "ok" if model is not None else "model_not_loaded",
        "model_loaded": model is not None,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/model/info")
def model_info():
    """Get information about the loaded model."""
    if model is None:
        return {"error": "No model loaded"}
    return {
        "type": type(model).__name__,
        "n_estimators": model.n_estimators,
        "max_depth": model.max_depth,
        "features": ["temperature", "humidity", "co2", "wind_speed"],
        "feature_importances": dict(
            zip(
                ["temperature", "humidity", "co2", "wind_speed"],
                [round(x, 4) for x in model.feature_importances_],
            )
        ),
    }
