# 🔥 Hệ Thống Cảnh Báo Sớm Cháy Rừng

Hệ thống IoT/AI giám sát và cảnh báo sớm cháy rừng — triển khai hoàn toàn bằng Docker.

**Khu vực giám sát:** Sóc Sơn (Hà Nội) & Thanh Hóa

## Kiến trúc hệ thống

```
                    ┌─────────────┐
                    │  IoT Sensors │  (ESP32/RPi + LoRa/4G)
                    └──────┬──────┘
                           │ MQTT
                    ┌──────▼──────┐
                    │  Mosquitto  │  MQTT Broker (:1883)
                    └──────┬──────┘
                           │
              ┌────────────┼────────────┐
              │            │            │
       ┌──────▼──────┐    │     ┌──────▼──────┐
       │   FastAPI    │    │     │   Sensor    │
       │  API Gateway │◄───┘     │  Simulator  │
       │   (:8000)    │          │  (dev only) │
       └──────┬──────┘          └─────────────┘
              │
       ┌──────┼──────────────┐
       │      │              │
┌──────▼──┐ ┌─▼────────┐ ┌──▼──────────┐
│ Timescale│ │ AI/ML    │ │  GeoServer  │
│   DB     │ │ Service  │ │  (viễn trắc)│
│ (:5432)  │ │ (:8001)  │ │  (:8080)    │
└────┬─────┘ └──────────┘ └─────────────┘
     │
┌────▼─────┐  ┌───────────┐
│ Grafana  │  │ Dashboard │
│ (:3001)  │  │  Next.js  │
└──────────┘  │  (:3000)  │
              └───────────┘
```

## Yêu cầu

- [Docker](https://www.docker.com/) >= 24
- [Docker Compose](https://docs.docker.com/compose/) V2
- RAM >= 4GB (khuyến nghị 8GB)

## Khởi động nhanh

```bash
# 1. Clone repo
git clone https://github.com/doanngocminhthang/wildfire-docker.git
cd wildfire-docker

# 2. Copy env
cp .env.example .env

# 3. Khởi động toàn bộ (chế độ dev + sensor simulator)
make dev

# Hoặc dùng docker compose trực tiếp:
docker compose --profile simulator up --build -d
```

## Services & Ports

| Service | Port | URL | Mô tả |
|---------|------|-----|--------|
| Dashboard | 3000 | http://localhost:3000 | Giao diện giám sát Next.js |
| API Gateway | 8000 | http://localhost:8000/docs | REST API + Swagger docs |
| AI Service | 8001 | http://localhost:8001/docs | ML inference endpoint |
| MQTT Broker | 1883 | mqtt://localhost:1883 | Mosquitto (WebSocket: 9001) |
| TimescaleDB | 5432 | localhost:5432 | PostgreSQL + time-series |
| GeoServer | 8080 | http://localhost:8080/geoserver | Bản đồ viễn trắc |
| Grafana | 3001 | http://localhost:3001 | Charts & monitoring |

## Lệnh thường dùng

```bash
# Khởi động / Dừng
make dev              # Dev mode (tất cả + simulator)
make start            # Production mode (không có simulator)
make stop             # Dừng tất cả
make clean            # Xóa tất cả (containers + volumes)

# Logs
make logs             # Tất cả logs
make logs-api         # Chỉ API
make logs-ai          # Chỉ AI service
make logs-sim         # Chỉ sensor simulator

# Simulator
make sim              # Bật simulator
make sim-stop         # Tắt simulator

# Kiểm tra
make health           # Health check tất cả services
make status           # Docker compose status
make db               # Truy cập database shell
```

## API Endpoints

### Sensor Data
```
POST /api/v1/sensors/data     — Gửi dữ liệu cảm biến
GET  /api/v1/sensors/data     — Lấy dữ liệu cảm biến gần nhất
GET  /api/v1/sensors/stations/{id}/latest  — Dữ liệu mới nhất của trạm
```

### Alerts
```
GET   /api/v1/alerts/              — Danh sách cảnh báo
GET   /api/v1/alerts/stats         — Thống kê cảnh báo
PATCH /api/v1/alerts/{id}/acknowledge  — Xác nhận cảnh báo
```

### AI Prediction
```
POST /predict        — Dự đoán nguy cơ cháy (single)
POST /predict/batch  — Dự đoán hàng loạt
GET  /model/info     — Thông tin model
```

### Ví dụ gửi dữ liệu cảm biến
```bash
curl -X POST http://localhost:8000/api/v1/sensors/data \
  -H "Content-Type: application/json" \
  -d '{
    "station_id": "SS-001",
    "temperature": 45.2,
    "humidity": 15.0,
    "co2": 1200,
    "wind_speed": 25.0,
    "latitude": 21.25,
    "longitude": 105.82
  }'
```

### Ví dụ gọi AI prediction
```bash
curl -X POST http://localhost:8001/predict \
  -H "Content-Type: application/json" \
  -d '{
    "temperature": 52.0,
    "humidity": 12.0,
    "co2": 1800,
    "wind_speed": 30.0
  }'
```

## Trạm giám sát

| ID | Tên | Khu vực | Tọa độ |
|----|-----|---------|--------|
| SS-001 | Sóc Sơn - Đông Bắc | Sóc Sơn | 21.25°N, 105.82°E |
| SS-002 | Sóc Sơn - Trung Tâm | Sóc Sơn | 21.235°N, 105.805°E |
| SS-003 | Sóc Sơn - Tây Nam | Sóc Sơn | 21.22°N, 105.79°E |
| TH-001 | Thanh Hóa - Bến En | Thanh Hóa | 19.64°N, 105.55°E |
| TH-002 | Thanh Hóa - Cúc Phương | Thanh Hóa | 20.25°N, 105.71°E |
| TH-003 | Thanh Hóa - Pù Luông | Thanh Hóa | 20.41°N, 105.17°E |

## Cấu trúc thư mục

```
wildfire-docker/
├── docker-compose.yml          # Orchestration toàn bộ
├── .env.example                # Environment template
├── Makefile                    # Shortcut commands
├── services/
│   ├── api/                    # FastAPI gateway
│   │   ├── Dockerfile
│   │   └── app/
│   │       ├── main.py         # Entry point
│   │       ├── core/           # Config, DB, MQTT
│   │       ├── models/         # SQLAlchemy models
│   │       ├── routers/        # API routes
│   │       ├── schemas/        # Pydantic schemas
│   │       └── services/       # Business logic (alert engine)
│   ├── ai-service/             # ML inference
│   │   ├── Dockerfile
│   │   ├── main.py             # FastAPI prediction endpoint
│   │   └── train_model.py      # Random Forest training
│   ├── dashboard/              # Next.js UI
│   │   ├── Dockerfile
│   │   └── src/app/
│   └── sensor-simulator/       # IoT data generator
│       ├── Dockerfile
│       └── simulator.py        # MQTT publisher
├── config/
│   ├── mosquitto/              # MQTT broker config
│   ├── timescaledb/            # DB init SQL
│   ├── grafana/                # Grafana provisioning
│   └── geoserver/              # GeoServer config
└── scripts/
    ├── start.sh
    ├── stop.sh
    └── dev.sh
```

## Mức cảnh báo

| Level | Điểm số | Điều kiện |
|-------|---------|-----------|
| 🟢 Safe | 0 - 0.15 | Bình thường |
| 🟡 Low | 0.15 - 0.30 | Khô, nóng nhẹ |
| 🟠 Medium | 0.30 - 0.50 | Nhiệt cao, ẩm thấp |
| 🔴 High | 0.50 - 0.75 | Nguy cơ cháy cao |
| ⚫ Critical | 0.75 - 1.00 | Cần hành động ngay |

## Production Checklist

- [ ] Thay đổi tất cả passwords trong `.env`
- [ ] Cấu hình MQTT authentication (disable `allow_anonymous`)
- [ ] SSL/TLS cho MQTT và API
- [ ] Reverse proxy (nginx/traefik) cho HTTPS
- [ ] Backup strategy cho TimescaleDB
- [ ] Upload ảnh vệ tinh vào GeoServer
- [ ] Train lại model với dữ liệu thực tế
- [ ] Tích hợp Telegram/SMS alerting
- [ ] Kết nối cảm biến thực (ESP32 + LoRa)

## Quy trình phát triển

Tất cả tài liệu cộng tác nằm trong [`docs/`](./docs):

- [`CONTRIBUTING.md`](./CONTRIBUTING.md) — chiến lược nhánh, commit, PR, review, DoR/DoD, release.
- [`docs/dev-process.md`](./docs/dev-process.md) — sơ đồ vòng đời từ ý tưởng đến production.
- [`docs/development.md`](./docs/development.md) — dựng môi trường local, biến môi trường, lệnh thường dùng, xử lý sự cố.
- [`docs/architecture.md`](./docs/architecture.md) — modular monolith và các domain (stations, observations, alerts, GIS, camera-AI, drone, reporting).
- [`docs/deployment.md`](./docs/deployment.md) — triển khai staging/production, backup, rollback, vận hành hàng ngày.
- [`docs/runbook.md`](./docs/runbook.md) — xử lý sự cố vận hành.
- [`docs/security.md`](./docs/security.md) — checklist & quy tắc bảo mật.
- [`CHANGELOG.md`](./CHANGELOG.md) — lịch sử thay đổi.

CI tự động: xem `.github/workflows/ci.yml` (validate compose, lint/test Python, build dashboard, build images, kiểm tra docs).

## License

MIT
