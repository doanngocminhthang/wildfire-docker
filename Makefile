.PHONY: dev start stop build logs clean test

# Development mode (all services + simulator)
dev:
	bash scripts/dev.sh

# Production mode (no simulator)
start:
	bash scripts/start.sh

# Stop all services
stop:
	bash scripts/stop.sh

# Build all images
build:
	docker compose build

# Follow all logs
logs:
	docker compose --profile simulator logs -f

# Follow specific service
logs-api:
	docker compose logs -f api

logs-ai:
	docker compose logs -f ai-service

logs-sim:
	docker compose logs -f sensor-sim

logs-mqtt:
	docker compose logs -f mosquitto

# Start only simulator
sim:
	docker compose --profile simulator up -d sensor-sim

# Stop simulator
sim-stop:
	docker compose --profile simulator stop sensor-sim

# Clean everything (including volumes)
clean:
	docker compose --profile simulator down -v --remove-orphans
	docker system prune -f

# Database shell
db:
	docker compose exec timescaledb psql -U wildfire -d wildfire_db

# Health check
health:
	@echo "=== Service Health ==="
	@curl -sf http://localhost:8000/api/v1/health | python3 -m json.tool 2>/dev/null || echo "❌ API down"
	@curl -sf http://localhost:8001/health | python3 -m json.tool 2>/dev/null || echo "❌ AI Service down"
	@echo ""
	@docker compose ps

# Status
status:
	docker compose --profile simulator ps
