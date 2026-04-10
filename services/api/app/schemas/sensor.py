from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class SensorDataIn(BaseModel):
    """Incoming sensor data payload from MQTT or REST."""

    station_id: str = Field(..., min_length=1, max_length=50, examples=["SS-001"])
    temperature: float = Field(..., ge=-40, le=100, description="Temperature in °C")
    humidity: float = Field(..., ge=0, le=100, description="Humidity in %")
    co2: Optional[float] = Field(None, ge=0, le=10000, description="CO₂ in ppm")
    wind_speed: Optional[float] = Field(None, ge=0, le=200, description="Wind speed in km/h")
    smoke_level: Optional[float] = Field(None, ge=0, le=1, description="Smoke level 0-1")
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    recorded_at: Optional[datetime] = None


class SensorDataOut(SensorDataIn):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class AlertOut(BaseModel):
    id: int
    station_id: str
    level: str
    fire_risk_score: Optional[float] = None
    source: str
    message: Optional[str] = None
    temperature: Optional[float] = None
    humidity: Optional[float] = None
    co2: Optional[float] = None
    wind_speed: Optional[float] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    acknowledged: int = 0
    created_at: datetime

    class Config:
        from_attributes = True
