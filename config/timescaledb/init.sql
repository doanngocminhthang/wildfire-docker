-- Wildfire Early Warning — Database initialization
-- Creates tables and enables TimescaleDB hypertable for time-series data

-- Enable TimescaleDB extension
CREATE EXTENSION IF NOT EXISTS timescaledb;
CREATE EXTENSION IF NOT EXISTS postgis;

-- Stations
CREATE TABLE IF NOT EXISTS stations (
    id SERIAL PRIMARY KEY,
    station_id VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(200) NOT NULL,
    location TEXT,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    altitude DOUBLE PRECISION,
    region VARCHAR(100),
    status VARCHAR(20) DEFAULT 'active',
    installed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Sensor Readings (time-series)
CREATE TABLE IF NOT EXISTS sensor_readings (
    id SERIAL,
    station_id VARCHAR(50) NOT NULL,
    temperature DOUBLE PRECISION NOT NULL,
    humidity DOUBLE PRECISION NOT NULL,
    co2 DOUBLE PRECISION,
    wind_speed DOUBLE PRECISION,
    smoke_level DOUBLE PRECISION,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    recorded_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Convert to hypertable (TimescaleDB time-series optimization)
SELECT create_hypertable('sensor_readings', 'created_at', if_not_exists => TRUE);

-- Create index for fast station lookups
CREATE INDEX IF NOT EXISTS idx_sensor_station_time
    ON sensor_readings (station_id, created_at DESC);

-- Alerts
CREATE TABLE IF NOT EXISTS alerts (
    id SERIAL PRIMARY KEY,
    station_id VARCHAR(50) NOT NULL,
    level VARCHAR(20) NOT NULL,
    fire_risk_score DOUBLE PRECISION,
    source VARCHAR(20) NOT NULL,
    message TEXT,
    temperature DOUBLE PRECISION,
    humidity DOUBLE PRECISION,
    co2 DOUBLE PRECISION,
    wind_speed DOUBLE PRECISION,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    acknowledged INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_alerts_station ON alerts (station_id);
CREATE INDEX IF NOT EXISTS idx_alerts_level ON alerts (level);
CREATE INDEX IF NOT EXISTS idx_alerts_time ON alerts (created_at DESC);

-- Seed monitoring stations
INSERT INTO stations (station_id, name, latitude, longitude, region, status) VALUES
    ('SS-001', 'Sóc Sơn - Đông Bắc', 21.2500, 105.8200, 'Sóc Sơn', 'active'),
    ('SS-002', 'Sóc Sơn - Trung Tâm', 21.2350, 105.8050, 'Sóc Sơn', 'active'),
    ('SS-003', 'Sóc Sơn - Tây Nam', 21.2200, 105.7900, 'Sóc Sơn', 'active'),
    ('TH-001', 'Thanh Hóa - Bến En', 19.6400, 105.5500, 'Thanh Hóa', 'active'),
    ('TH-002', 'Thanh Hóa - Cúc Phương', 20.2500, 105.7100, 'Thanh Hóa', 'active'),
    ('TH-003', 'Thanh Hóa - Pù Luông', 20.4100, 105.1700, 'Thanh Hóa', 'active')
ON CONFLICT (station_id) DO NOTHING;

-- Continuous aggregate for hourly stats (TimescaleDB)
CREATE MATERIALIZED VIEW IF NOT EXISTS sensor_hourly
WITH (timescaledb.continuous) AS
SELECT
    time_bucket('1 hour', created_at) AS bucket,
    station_id,
    AVG(temperature) AS avg_temp,
    MAX(temperature) AS max_temp,
    AVG(humidity) AS avg_humidity,
    MIN(humidity) AS min_humidity,
    AVG(co2) AS avg_co2,
    MAX(co2) AS max_co2,
    AVG(wind_speed) AS avg_wind,
    COUNT(*) AS reading_count
FROM sensor_readings
GROUP BY bucket, station_id
WITH NO DATA;

SELECT add_continuous_aggregate_policy('sensor_hourly',
    start_offset => INTERVAL '3 hours',
    end_offset => INTERVAL '1 hour',
    schedule_interval => INTERVAL '1 hour',
    if_not_exists => TRUE
);

-- Data retention: auto-remove raw data older than 90 days
SELECT add_retention_policy('sensor_readings', INTERVAL '90 days', if_not_exists => TRUE);
