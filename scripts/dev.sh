#!/bin/bash
# 🔥 Wildfire — Development mode (with hot-reload + simulator)
set -e

echo "🔧 Starting in DEVELOPMENT mode..."

# Copy .env if not exists
if [ ! -f .env ]; then
    cp .env.example .env
    echo "📝 Created .env from .env.example"
fi

# Build and start all services including simulator
docker compose --profile simulator up --build -d

echo ""
echo "✅ Dev environment running!"
echo ""
echo "   📊 Dashboard:     http://localhost:3000"
echo "   🔗 API Docs:      http://localhost:8000/docs"
echo "   🤖 AI Docs:       http://localhost:8001/docs"
echo "   📡 MQTT:          localhost:1883"
echo "   🗺️  GeoServer:     http://localhost:8080/geoserver"
echo "   📈 Grafana:       http://localhost:3001"
echo "   🗄️  TimescaleDB:   localhost:5432"
echo ""
echo "📡 Sensor simulator is running (sending data every ${SENSOR_INTERVAL:-10}s)"
echo ""
echo "📋 Follow logs:"
echo "   docker compose --profile simulator logs -f"
echo ""
echo "🔍 Follow specific service:"
echo "   docker compose logs -f api"
echo "   docker compose logs -f ai-service"
echo "   docker compose logs -f sensor-sim"
