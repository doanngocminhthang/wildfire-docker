#!/bin/bash
# 🔥 Wildfire Early Warning — Start all services
set -e

echo "=========================================="
echo "🔥 Wildfire Early Warning System"
echo "   Starting all services..."
echo "=========================================="

# Copy .env if not exists
if [ ! -f .env ]; then
    cp .env.example .env
    echo "📝 Created .env from .env.example"
fi

# Start infrastructure first
echo ""
echo "📦 Starting infrastructure (DB, MQTT, GeoServer)..."
docker compose up -d mosquitto timescaledb geoserver

echo "⏳ Waiting for databases to be healthy..."
docker compose exec timescaledb pg_isready -U wildfire -d wildfire_db --timeout=30 || true
sleep 5

# Start application services
echo ""
echo "🚀 Starting application services..."
docker compose up -d api ai-service dashboard grafana

echo ""
echo "=========================================="
echo "✅ All services started!"
echo ""
echo "   📊 Dashboard:  http://localhost:3000"
echo "   🔗 API:        http://localhost:8000/docs"
echo "   🤖 AI Service: http://localhost:8001/docs"
echo "   📡 MQTT:       localhost:1883"
echo "   🗺️  GeoServer:  http://localhost:8080/geoserver"
echo "   📈 Grafana:    http://localhost:3001"
echo "   🗄️  Database:   localhost:5432"
echo "=========================================="
echo ""
echo "💡 To start sensor simulator:"
echo "   docker compose --profile simulator up -d sensor-sim"
echo ""
echo "📋 View logs:"
echo "   docker compose logs -f"
