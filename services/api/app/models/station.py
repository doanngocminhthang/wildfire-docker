from sqlalchemy import Column, DateTime, Float, Integer, String, Text
from sqlalchemy.sql import func

from ..core.database import Base


class Station(Base):
    """Monitoring stations deployed in the forest."""

    __tablename__ = "stations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    station_id = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(200), nullable=False)
    location = Column(Text, nullable=True, comment="Description of location")
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    altitude = Column(Float, nullable=True, comment="meters")
    region = Column(String(100), nullable=True, comment="Sóc Sơn, Thanh Hóa, etc.")
    status = Column(String(20), default="active", comment="active|inactive|maintenance")
    installed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    def __repr__(self):
        return f"<Station {self.station_id} - {self.name}>"
