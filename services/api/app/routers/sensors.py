from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..core.database import get_db
from ..models.sensor import SensorReading
from ..schemas.sensor import SensorDataIn, SensorDataOut
from ..services.alert_engine import evaluate_sensor_data

router = APIRouter(prefix="/sensors", tags=["Sensors"])


@router.post("/data", response_model=SensorDataOut, status_code=201)
def ingest_sensor_data(data: SensorDataIn, db: Session = Depends(get_db)):
    """
    Receive sensor data via REST (alternative to MQTT).
    Stores reading and evaluates fire risk.
    """
    reading = SensorReading(
        station_id=data.station_id,
        temperature=data.temperature,
        humidity=data.humidity,
        co2=data.co2,
        wind_speed=data.wind_speed,
        smoke_level=data.smoke_level,
        latitude=data.latitude,
        longitude=data.longitude,
        recorded_at=data.recorded_at,
    )
    db.add(reading)
    db.commit()
    db.refresh(reading)

    # Evaluate for fire risk
    evaluate_sensor_data(data.model_dump())

    return reading


@router.get("/data", response_model=list[SensorDataOut])
def get_sensor_readings(
    station_id: Optional[str] = Query(None),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    """Get recent sensor readings, optionally filtered by station."""
    query = db.query(SensorReading).order_by(SensorReading.created_at.desc())
    if station_id:
        query = query.filter(SensorReading.station_id == station_id)
    return query.limit(limit).all()


@router.get("/stations/{station_id}/latest", response_model=Optional[SensorDataOut])
def get_latest_reading(station_id: str, db: Session = Depends(get_db)):
    """Get the most recent reading for a specific station."""
    return (
        db.query(SensorReading)
        .filter(SensorReading.station_id == station_id)
        .order_by(SensorReading.created_at.desc())
        .first()
    )
