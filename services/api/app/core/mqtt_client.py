import json
import logging
from datetime import datetime, timezone

import paho.mqtt.client as mqtt

from .config import settings

logger = logging.getLogger(__name__)

mqtt_client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="wildfire-api")


def on_connect(client, userdata, flags, rc, properties=None):
    logger.info(f"Connected to MQTT broker (rc={rc})")
    client.subscribe(settings.MQTT_TOPIC_SENSOR, qos=1)
    logger.info(f"Subscribed to {settings.MQTT_TOPIC_SENSOR}")


def on_message(client, userdata, msg):
    """Process incoming sensor data from MQTT."""
    try:
        payload = json.loads(msg.payload.decode())
        logger.info(f"Sensor data from {msg.topic}: {payload}")

        # Import here to avoid circular dependency
        from ..services.alert_engine import evaluate_sensor_data

        evaluate_sensor_data(payload)
    except json.JSONDecodeError:
        logger.warning(f"Invalid JSON from {msg.topic}: {msg.payload}")
    except Exception as e:
        logger.error(f"Error processing MQTT message: {e}")


def publish_alert(alert_data: dict):
    """Publish alert to MQTT alert topic."""
    alert_data["timestamp"] = datetime.now(timezone.utc).isoformat()
    mqtt_client.publish(
        settings.MQTT_TOPIC_ALERT,
        json.dumps(alert_data),
        qos=1,
    )
    logger.warning(f"🔥 ALERT published: {alert_data}")


def start_mqtt():
    mqtt_client.on_connect = on_connect
    mqtt_client.on_message = on_message
    try:
        mqtt_client.connect(settings.MQTT_BROKER_HOST, settings.MQTT_BROKER_PORT, keepalive=60)
        mqtt_client.loop_start()
        logger.info("MQTT client started")
    except Exception as e:
        logger.error(f"Failed to connect to MQTT broker: {e}")


def stop_mqtt():
    mqtt_client.loop_stop()
    mqtt_client.disconnect()
    logger.info("MQTT client stopped")
