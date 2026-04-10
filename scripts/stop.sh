#!/bin/bash
# 🔥 Wildfire Early Warning — Stop all services
set -e

echo "Stopping all services..."
docker compose --profile simulator down

echo "✅ All services stopped."
echo ""
echo "💡 To also remove data volumes:"
echo "   docker compose --profile simulator down -v"
