# Hướng dẫn phát triển local — Wildfire Early Warning System

Tài liệu này mô tả cách dựng môi trường phát triển trên máy cá nhân, các lệnh thường dùng, biến môi trường, và xử lý sự cố.

> Trước khi đọc tài liệu này: hãy đọc [`README.md`](../README.md) và [`CONTRIBUTING.md`](../CONTRIBUTING.md).

## 1. Yêu cầu

| Công cụ | Phiên bản tối thiểu | Ghi chú |
|---------|---------------------|---------|
| Docker Engine | 24.x | Bao gồm Compose V2 (`docker compose ...`) |
| GNU Make | 4.x | Dùng các shortcut trong `Makefile` |
| Git | 2.30+ | |
| Python (host) | 3.10+ | Tùy chọn — chỉ cần khi chạy script ngoài Docker |
| Node.js (host) | 20 LTS | Tùy chọn — chỉ cần khi chạy dashboard ngoài Docker |
| RAM | 4 GB tối thiểu, 8 GB khuyến nghị | GeoServer + TimescaleDB tốn RAM |
| Disk | 10 GB cho images & volumes | |

Hệ điều hành: Linux, macOS, Windows (WSL2).

## 2. Cài đặt nhanh

```bash
git clone https://github.com/doanngocminhthang/wildfire-docker.git
cd wildfire-docker
cp .env.example .env       # đổi password/secret nếu chia sẻ máy
make dev                   # build + start tất cả service kèm simulator
```

Truy cập:
- Dashboard: http://localhost:3000
- API docs: http://localhost:8000/docs
- AI service docs: http://localhost:8001/docs
- Grafana: http://localhost:3001 (mặc định `admin / wildfire`)
- GeoServer: http://localhost:8080/geoserver

## 3. Cấu trúc công việc theo service

| Service | Ngôn ngữ | Khi cần sửa | Lệnh chạy lại |
|---------|----------|-------------|---------------|
| `api` | Python / FastAPI | Endpoint, alert engine, schema DB | `docker compose up -d --build api` |
| `ai-service` | Python / scikit-learn | Inference, training | `docker compose up -d --build ai-service` |
| `dashboard` | Next.js 14 / TypeScript | UI, bản đồ Leaflet | `docker compose up -d --build dashboard` |
| `sensor-sim` | Python | Mock dữ liệu IoT | `docker compose --profile simulator up -d --build sensor-sim` |
| `mosquitto` | Eclipse Mosquitto 2 | Cấu hình broker | `docker compose restart mosquitto` |
| `timescaledb` | PostgreSQL 16 + TimescaleDB | Init SQL, hypertable | xem [§ 6 Database](#6-database) |
| `geoserver` | GeoServer 2.25 | Layer, workspace | `docker compose restart geoserver` |
| `grafana` | Grafana 11 | Dashboard, datasource | `docker compose restart grafana` |

## 4. Biến môi trường

Toàn bộ biến nằm trong `.env` (sao chép từ `.env.example`). Các biến quan trọng:

| Biến | Mặc định | Mục đích |
|------|----------|---------|
| `POSTGRES_DB` / `POSTGRES_USER` / `POSTGRES_PASSWORD` | `wildfire_db` / `wildfire` / `wildfire_secret` | Credential TimescaleDB |
| `DB_PORT` | `5432` | Cổng host map vào DB |
| `MQTT_PORT` / `MQTT_WS_PORT` | `1883` / `9001` | MQTT TCP & WebSocket |
| `API_PORT` / `AI_PORT` | `8000` / `8001` | Cổng FastAPI |
| `DASHBOARD_PORT` / `GRAFANA_PORT` / `GEOSERVER_PORT` | `3000` / `3001` / `8080` | Cổng UI |
| `GEOSERVER_ADMIN_USER` / `GEOSERVER_ADMIN_PASSWORD` | `admin` / `geoserver` | **Đổi ngay khi public** |
| `GRAFANA_USER` / `GRAFANA_PASSWORD` | `admin` / `wildfire` | **Đổi ngay khi public** |
| `SENSOR_INTERVAL` | `10` | Giây giữa 2 lần publish của simulator |
| `FIRE_EVENT_CHANCE` | `0.05` | Xác suất sinh sự kiện cháy giả lập |
| `DEBUG` | `false` | Bật log chi tiết cho FastAPI |

> Không commit file `.env`. Nếu cần thêm biến mới: cập nhật `.env.example`, `docker-compose.yml`, và mục này.

## 5. Lệnh thường dùng

```bash
# Vòng đời
make dev          # khởi động dev (kèm simulator)
make start        # khởi động không simulator
make stop         # dừng
make clean        # dừng + xóa volume + prune

# Build
docker compose build                 # build tất cả
docker compose build api ai-service  # build chọn lọc

# Logs
make logs                 # toàn bộ
make logs-api             # 1 service
docker compose logs -f --tail=200 api

# Trạng thái & sức khỏe
make status
make health

# Shell vào container
docker compose exec api bash
docker compose exec timescaledb bash
make db                   # mở psql vào DB
```

## 6. Database

- DB chạy trên image `timescale/timescaledb-ha:pg16`.
- Script khởi tạo: `config/timescaledb/init.sql` chạy 1 lần khi volume rỗng.
- Hypertable cho time-series cảm biến nên dùng `create_hypertable(...)` (xem `init.sql`).

```bash
# Mở psql
make db

# Backup nhanh
docker compose exec -T timescaledb pg_dump -U wildfire wildfire_db | gzip > backup-$(date +%F).sql.gz

# Restore
gunzip -c backup-YYYY-MM-DD.sql.gz | docker compose exec -T timescaledb psql -U wildfire -d wildfire_db

# Reset DB (xóa sạch dữ liệu local)
docker compose down
docker volume rm wf-timescaledb-data
docker compose up -d timescaledb
```

> Migration: chưa tích hợp Alembic — khi schema thay đổi, viết SQL idempotent vào `config/timescaledb/init.sql` hoặc tạo thư mục `migrations/` và bàn lại với DevOps trước khi merge. Mọi thay đổi schema phải đi kèm tài liệu rollback.

## 7. MQTT

- Broker: Mosquitto, mặc định cho phép anonymous trong môi trường dev.
- Cổng TCP `1883`, WebSocket `9001`.
- Topic chính: `wildfire/sensors/<station_id>/data` (xem `services/sensor-simulator/simulator.py`).

```bash
# Subscribe debug
docker compose exec mosquitto mosquitto_sub -h localhost -t 'wildfire/#' -v

# Publish thử
docker compose exec mosquitto mosquitto_pub -h localhost \
  -t 'wildfire/sensors/SS-001/data' \
  -m '{"temperature":42,"humidity":18,"co2":1200,"wind_speed":15}'
```

## 8. Phát triển từng service

### 8.1 API (FastAPI)
```bash
# Chạy lint nội bộ container (nếu đã thêm vào image)
docker compose exec api python -m compileall app

# Hot reload: code đã được mount vào container (volume ./services/api:/app)
# Sửa file → uvicorn tự reload nếu Dockerfile bật --reload trong dev profile
```

Chạy ngoài Docker (tùy chọn, để debug bằng IDE):
```bash
cd services/api
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL=postgresql://wildfire:wildfire_secret@localhost:5432/wildfire_db
export MQTT_BROKER_HOST=localhost
uvicorn app.main:app --reload
```

### 8.2 AI service
```bash
# Train lại model
docker compose exec ai-service python train_model.py

# Test inference nhanh
curl -X POST http://localhost:8001/predict \
  -H 'Content-Type: application/json' \
  -d '{"temperature":52,"humidity":12,"co2":1800,"wind_speed":30}'
```

### 8.3 Dashboard (Next.js)
```bash
cd services/dashboard
npm ci
npm run lint
npm run build      # kiểm tra build production
npm run dev        # dev local cổng 3000 (nhớ tắt container dashboard nếu trùng cổng)
```

### 8.4 Sensor simulator
```bash
# Chạy thủ công 1 lần
docker compose run --rm sensor-sim python simulator.py
```

## 9. Kiểm thử

Đến nay repo chưa có test suite chính thức. Khi thêm test:

- Python (api, ai-service, simulator): dùng `pytest`. Đặt test trong `services/<svc>/tests/`. Chạy:
  ```bash
  docker compose exec api pytest -q
  ```
- TypeScript (dashboard): dùng Vitest hoặc Jest, đặt cạnh component (`*.test.tsx`).
- Integration: viết script bash gọi API/MQTT thực tế thông qua simulator.

CI sẽ tự động phát hiện và chạy test khi `pytest` hoặc `npm test` script tồn tại.

## 10. Xử lý sự cố thường gặp

| Triệu chứng | Nguyên nhân hay gặp | Cách xử lý |
|-------------|---------------------|------------|
| `port is already allocated` | Cổng host đang bị chiếm | Đổi `*_PORT` trong `.env` hoặc `lsof -i :<port>` |
| API không kết nối DB | DB chưa healthy | `docker compose ps`, đợi `timescaledb` `healthy` |
| MQTT subscribe rỗng | Simulator chưa bật | `make sim`, kiểm tra `make logs-sim` |
| Dashboard 502/timeout | API chưa lên | `make logs-api`, kiểm tra `/api/v1/health` |
| GeoServer khởi động lâu | Bình thường — `start_period: 60s` | Đợi 1–2 phút, xem log |
| Build chậm | Cache hỏng | `docker compose build --no-cache <service>` |
| Hết dung lượng | Image/volume cũ | `docker system prune -af` (cẩn thận) |

## 11. Trước khi mở Pull Request

Chạy danh sách kiểm tra tối thiểu:

```bash
# 1. Compose hợp lệ
docker compose config -q

# 2. Build image của service đã sửa
docker compose build <service>

# 3. Start end-to-end
make dev

# 4. Smoke test
make health
curl -f http://localhost:8000/api/v1/health

# 5. Lint/test cho service Python (nếu có pytest)
docker compose exec api pytest -q || true

# 6. Lint dashboard (nếu sửa)
cd services/dashboard && npm ci && npm run lint && npm run build
```

Nếu mọi bước trên xanh và đã đọc [`CONTRIBUTING.md`](../CONTRIBUTING.md) → mở PR theo template.
