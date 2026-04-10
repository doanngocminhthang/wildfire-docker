from datetime import datetime

from sqlalchemy import Column, DateTime, Float, Integer, String
from sqlalchemy.sql import func

from ..core.database import Base


class SensorReading(Base):
    """Time-series sensor data from field stations."""

    __tablename__ = "sensor_readings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    station_id = Column(String(50), nullable=False, index=True)
    temperature = Column(Float, nullable=False, comment="°C")
    humidity = Column(Float, nullable=False, comment="%")
    co2 = Column(Float, nullable=True, comment="ppm")
    wind_speed = Column(Float, nullable=True, comment="km/h")
    smoke_level = Column(Float, nullable=True, comment="0-1 normalized")
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    recorded_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    def __repr__(self):
        return f"<SensorReading station={self.station_id} temp={self.temperature}°C>"
