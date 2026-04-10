"""
IoT Sensor Simulator — generates realistic wildfire sensor data.
Simulates multiple monitoring stations in Sóc Sơn and Thanh Hóa.
Publishes to MQTT broker every INTERVAL seconds.
"""

import json
import os
import random
import time
from datetime import datetime, timezone

import paho.mqtt.client as mqtt

# Config
MQTT_HOST = os.environ.get("MQTT_BROKER_HOST", "mosquitto")
MQTT_PORT = int(os.environ.get("MQTT_BROKER_PORT", "1883"))
INTERVAL = int(os.environ.get("SENSOR_INTERVAL", "10"))
FIRE_EVENT_CHANCE = float(os.environ.get("FIRE_EVENT_CHANCE", "0.05"))

# Monitoring stations
STATIONS = [
    {"id": "SS-001", "name": "Sóc Sơn - Đông Bắc", "lat": 21.2500, "lon": 105.8200, "region": "Sóc Sơn"},
    {"id": "SS-002", "name": "Sóc Sơn - Trung Tâm", "lat": 21.2350, "lon": 105.8050, "region": "Sóc Sơn"},
    {"id": "SS-003", "name": "Sóc Sơn - Tây Nam", "lat": 21.2200, "lon": 105.7900, "region": "Sóc Sơn"},
    {"id": "TH-001", "name": "Thanh Hóa - Bến En", "lat": 19.6400, "lon": 105.5500, "region": "Thanh Hóa"},
    {"id": "TH-002", "name": "Thanh Hóa - Cúc Phương", "lat": 20.2500, "lon": 105.7100, "region": "Thanh Hóa"},
    {"id": "TH-003", "name": "Thanh Hóa - Pù Luông", "lat": 20.4100, "lon": 105.1700, "region": "Thanh Hóa"},
]


def generate_normal_reading(station: dict) -> dict:
    """Normal forest conditions."""
    return {
        "station_id": station["id"],
        "temperature": round(random.uniform(22, 36), 1),
        "humidity": round(random.uniform(45, 85), 1),
        "co2": round(random.uniform(350, 550), 0),
        "wind_speed": round(random.uniform(2, 15), 1),
        "smoke_level": round(random.uniform(0.0, 0.1), 3),
        "latitude": station["lat"] + random.uniform(-0.001, 0.001),
        "longitude": station["lon"] + random.uniform(-0.001, 0.001),
        "recorded_at": datetime.now(timezone.utc).isoformat(),
    }


def generate_fire_reading(station: dict) -> dict:
    """Simulated fire/pre-fire conditions."""
    return {
        "station_id": station["id"],
        "temperature": round(random.uniform(42, 70), 1),
        "humidity": round(random.uniform(8, 22), 1),
        "co2": round(random.uniform(900, 3000), 0),
        "wind_speed": round(random.uniform(18, 45), 1),
        "smoke_level": round(random.uniform(0.4, 1.0), 3),
        "latitude": station["lat"] + random.uniform(-0.001, 0.001),
        "longitude": station["lon"] + random.uniform(-0.001, 0.001),
        "recorded_at": datetime.now(timezone.utc).isoformat(),
    }


def on_connect(client, userdata, flags, rc, properties=None):
    if rc == 0:
        print(f"✅ Connected to MQTT broker at {MQTT_HOST}:{MQTT_PORT}")
    else:
        print(f"❌ Connection failed (rc={rc})")


def main():
    print("=" * 60)
    print("🌲 Wildfire Sensor Simulator")
    print(f"   Stations: {len(STATIONS)}")
    print(f"   Interval: {INTERVAL}s")
    print(f"   Fire event chance: {FIRE_EVENT_CHANCE * 100}%")
    print(f"   MQTT: {MQTT_HOST}:{MQTT_PORT}")
    print("=" * 60)

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="sensor-simulator")
    client.on_connect = on_connect

    # Retry connection
    while True:
        try:
            client.connect(MQTT_HOST, MQTT_PORT, keepalive=60)
            client.loop_start()
            break
        except Exception as e:
            print(f"⏳ Waiting for MQTT broker... ({e})")
            time.sleep(3)

    print(f"\n📡 Sending data every {INTERVAL}s...\n")

    cycle = 0
    while True:
        cycle += 1
        for station in STATIONS:
            # Decide if this reading is a fire event
            is_fire = random.random() < FIRE_EVENT_CHANCE

            if is_fire:
                reading = generate_fire_reading(station)
                emoji = "🔥"
            else:
                reading = generate_normal_reading(station)
                emoji = "🌡️"

            topic = f"wildfire/sensors/{station['id']}"
            payload = json.dumps(reading)
            client.publish(topic, payload, qos=1)

            print(
                f"{emoji} [{station['id']}] "
                f"T={reading['temperature']}°C "
                f"H={reading['humidity']}% "
                f"CO₂={reading['co2']}ppm "
                f"W={reading['wind_speed']}km/h"
            )

        print(f"--- Cycle {cycle} complete ({len(STATIONS)} stations) ---\n")
        time.sleep(INTERVAL)


if __name__ == "__main__":
    main()
