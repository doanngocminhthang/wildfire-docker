from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    APP_NAME: str = "Wildfire Early Warning API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # Database
    DATABASE_URL: str = "postgresql://wildfire:wildfire_secret@timescaledb:5432/wildfire_db"

    # MQTT Broker
    MQTT_BROKER_HOST: str = "mosquitto"
    MQTT_BROKER_PORT: int = 1883
    MQTT_TOPIC_SENSOR: str = "wildfire/sensors/#"
    MQTT_TOPIC_ALERT: str = "wildfire/alerts"

    # AI Service
    AI_SERVICE_URL: str = "http://ai-service:8001"

    # Alert thresholds (rule-based fallback)
    TEMP_THRESHOLD_WARNING: float = 40.0
    TEMP_THRESHOLD_CRITICAL: float = 55.0
    HUMIDITY_THRESHOLD_LOW: float = 20.0
    CO2_THRESHOLD_WARNING: float = 800.0
    CO2_THRESHOLD_CRITICAL: float = 1500.0
    WIND_THRESHOLD: float = 30.0

    # CORS
    CORS_ORIGINS: str = "http://localhost:3000,http://dashboard:3000"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
