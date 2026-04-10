"""
Alert engine — evaluates sensor data and triggers fire warnings.
Uses rule-based thresholds first, then optionally calls AI service.
"""

import logging
from typing import Optional

import httpx

from ..core.config import settings
from ..core.mqtt_client import publish_alert

logger = logging.getLogger(__name__)


def calculate_risk_level(
    temp: float,
    humidity: float,
    co2: Optional[float] = None,
    wind_speed: Optional[float] = None,
) -> tuple[str, float]:
    """
    Rule-based risk assessment.
    Returns (level, score) where score is 0.0 - 1.0.
    """
    score = 0.0

    # Temperature contribution (0-0.35)
    if temp >= settings.TEMP_THRESHOLD_CRITICAL:
        score += 0.35
    elif temp >= settings.TEMP_THRESHOLD_WARNING:
        score += 0.20
    elif temp >= 35.0:
        score += 0.10

    # Humidity contribution (0-0.25) — lower humidity = higher risk
    if humidity <= settings.HUMIDITY_THRESHOLD_LOW:
        score += 0.25
    elif humidity <= 30.0:
        score += 0.15
    elif humidity <= 40.0:
        score += 0.05

    # CO₂ contribution (0-0.25)
    if co2 is not None:
        if co2 >= settings.CO2_THRESHOLD_CRITICAL:
            score += 0.25
        elif co2 >= settings.CO2_THRESHOLD_WARNING:
            score += 0.15
        elif co2 >= 500.0:
            score += 0.05

    # Wind speed contribution (0-0.15)
    if wind_speed is not None:
        if wind_speed >= settings.WIND_THRESHOLD:
            score += 0.15
        elif wind_speed >= 20.0:
            score += 0.08

    # Determine level
    if score >= 0.75:
        level = "critical"
    elif score >= 0.50:
        level = "high"
    elif score >= 0.30:
        level = "medium"
    elif score >= 0.15:
        level = "low"
    else:
        level = "safe"

    return level, round(min(score, 1.0), 3)


async def get_ai_prediction(sensor_data: dict) -> Optional[dict]:
    """Call AI inference service for fire risk prediction."""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.post(f"{settings.AI_SERVICE_URL}/predict", json=sensor_data)
            if resp.status_code == 200:
                return resp.json()
    except Exception as e:
        logger.warning(f"AI service unavailable, using rule-based: {e}")
    return None


def evaluate_sensor_data(payload: dict):
    """
    Main evaluation: run rule-based, optionally enhance with AI.
    Publishes MQTT alert if risk is medium or above.
    """
    station_id = payload.get("station_id", "unknown")
    temp = payload.get("temperature", 0)
    humidity = payload.get("humidity", 100)
    co2 = payload.get("co2")
    wind_speed = payload.get("wind_speed")

    level, score = calculate_risk_level(temp, humidity, co2, wind_speed)

    if level in ("medium", "high", "critical"):
        alert_data = {
            "station_id": station_id,
            "level": level,
            "fire_risk_score": score,
            "source": "rule_based",
            "message": f"⚠️ {level.upper()} fire risk at {station_id}: "
            f"temp={temp}°C, humidity={humidity}%, CO₂={co2}ppm",
            "temperature": temp,
            "humidity": humidity,
            "co2": co2,
            "wind_speed": wind_speed,
            "latitude": payload.get("latitude"),
            "longitude": payload.get("longitude"),
        }
        publish_alert(alert_data)
        logger.warning(f"🔥 {level.upper()} risk at {station_id} (score={score})")
    else:
        logger.info(f"✅ {station_id}: {level} (score={score})")
