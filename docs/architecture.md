# Kiến trúc hệ thống — Wildfire Early Warning System

Tài liệu này mô tả cách phân chia domain trong **modular monolith** hiện tại và lộ trình tiến tới kiến trúc **event-driven**. Ngữ cảnh: hệ thống phục vụ Chi cục Kiểm lâm Sóc Sơn và Thanh Hóa, ưu tiên độ tin cậy ở môi trường mạng yếu và khả năng mở rộng dần theo thiết bị thực tế (cảm biến, camera, UAV).

## 1. Nguyên tắc thiết kế

1. **GIS-first**: mọi đối tượng quan trắc đều có toạ độ; truy vấn không gian là công dân hạng nhất.
2. **Time-series-first cho dữ liệu cảm biến**: lưu vào TimescaleDB hypertable, không nhồi vào bảng quan hệ thường.
3. **Modular monolith trước, event-driven sau**: tách module trong cùng một codebase API; chỉ tách service khi có nhu cầu thực tế (ví dụ camera-AI nặng GPU).
4. **Cảnh báo phải nhanh và idempotent**: alert engine phải xử lý được dữ liệu trùng / out-of-order do MQTT QoS thấp.
5. **Môi trường offline-friendly**: hệ thống có thể chạy độc lập tại trạm, chỉ đẩy báo cáo lên cấp trên định kỳ.

## 2. Sơ đồ tổng thể

```
                ┌──────────────────────────────────────────┐
                │              IoT FIELD LAYER             │
                │  Sensor (ESP32/RPi) · Camera · UAV/Drone │
                └─────────────┬────────────────┬───────────┘
                              │ MQTT/HTTP      │ RTSP/HTTP
                              ▼                ▼
                       ┌────────────┐   ┌─────────────┐
                       │ Mosquitto  │   │ Camera-AI   │
                       │ (broker)   │   │ ingest      │
                       └─────┬──────┘   └──────┬──────┘
                             │ subscribe       │ event
                             ▼                 ▼
                ┌──────────────────────────────────────┐
                │       MODULAR MONOLITH (FastAPI)     │
                │  ┌──────────┐ ┌──────────┐ ┌────────┐│
                │  │ stations │ │ observ.  │ │ alerts ││
                │  └──────────┘ └──────────┘ └────────┘│
                │  ┌──────────┐ ┌──────────┐ ┌────────┐│
                │  │ incidents│ │ reporting│ │  GIS   ││
                │  └──────────┘ └──────────┘ └────────┘│
                │  ┌──────────┐ ┌──────────┐           │
                │  │ camera-ai│ │  drone   │  (modules)│
                │  └──────────┘ └──────────┘           │
                └────────────┬──────────────┬──────────┘
                             │              │
                  ┌──────────▼─────┐  ┌─────▼────────┐
                  │ TimescaleDB    │  │ AI inference │
                  │ + PostGIS      │  │ (FastAPI)    │
                  └────┬───────────┘  └──────────────┘
                       │
                  ┌────▼──────┐  ┌────────────┐  ┌──────────┐
                  │ Dashboard │  │ Grafana    │  │ GeoServer│
                  │ (Next.js) │  │ (charts)   │  │ (raster) │
                  └───────────┘  └────────────┘  └──────────┘
```

## 3. Domain modules

> Tất cả module sống trong `services/api/app/`. Đường biên thể hiện qua thư mục `routers/`, `services/`, `models/`, `schemas/`. Quy ước: **không** import xuyên domain ngoài interface công khai (`__init__.py` hoặc `services/<domain>/__init__.py`).

### 3.1 stations
- Quản lý danh mục trạm cảm biến (id, tên, vị trí, vùng quản lý, trạng thái).
- CRUD nội bộ (chỉ admin kiểm lâm).
- Dữ liệu tham chiếu cho mọi observation/alert.

### 3.2 observations
- Lưu time-series từ cảm biến (`temperature`, `humidity`, `co2`, `wind_speed`, …).
- Bảng hypertable trong TimescaleDB.
- Đầu vào: API `POST /api/v1/sensors/data` hoặc consumer MQTT.
- Output: truy vấn theo trạm, theo khoảng thời gian, downsample.

### 3.3 incidents
- Mô hình "vụ việc" (đám cháy, nghi cháy, báo động giả) gom nhóm nhiều cảnh báo liên quan về cùng vị trí/khoảng thời gian.
- Trạng thái: `open`, `confirmed`, `false_alarm`, `closed`.
- Liên kết với báo cáo và lịch sử triển khai lực lượng.

### 3.4 alerts / notification
- **Alert engine**: nhận observation/event → tính điểm rủi ro (kết hợp AI service) → so sánh ngưỡng → sinh `alert` (`safe/low/medium/high/critical`).
- **Notification fanout**: dashboard realtime, Telegram/SMS, email, webhook.
- Idempotency theo `(station_id, window_start, level)` để tránh spam.

### 3.5 GIS / map
- Layer cơ sở: ranh giới hành chính, kiểm lâm, đường, thủy văn — host trên GeoServer.
- Layer tác vụ: vị trí trạm, vị trí cháy gần đây, hot-spot (raster), đường bay UAV.
- Truy vấn không gian: dùng PostGIS extension trong TimescaleDB cho bảng quan hệ; raster qua GeoServer WMS/WMTS.

### 3.6 camera-ai
- Hiện tại: service `ai-service` chạy Random Forest cho dữ liệu cảm biến.
- Lộ trình: ingest stream camera, chạy detection lửa/khói (YOLO hoặc tương đương), sinh event "camera-fire-detected" gửi vào module `alerts`.
- Tách thành microservice riêng khi cần GPU hoặc mở rộng theo trạm.

### 3.7 drone / UAV
- Lộ trình: nhận telemetry UAV, lên kế hoạch bay (mission), upload ảnh/orthomosaic vào GeoServer, đối chiếu với cảnh báo để xác minh hiện trường.
- Khi có drone thật: tách thành module riêng + service ingest.

### 3.8 reporting / audit
- Báo cáo định kỳ cho lãnh đạo: số cảnh báo, thời gian phản ứng, thống kê theo xã/khu vực.
- Audit log: ai ack cảnh báo, ai sửa trạm, ai xuất báo cáo.
- Xuất CSV/PDF; long-term: tích hợp Metabase/Superset.

## 4. Luồng dữ liệu chính

### 4.1 Luồng cảnh báo realtime
```
sensor → MQTT → mosquitto → api(consumer) → DB(hypertable)
                                        └─→ alert engine → ai-service.predict
                                                        └─→ alerts table
                                                        └─→ notification (Telegram/SMS/dashboard)
```

### 4.2 Luồng giám sát qua dashboard
```
dashboard → REST /api/v1/* → api → DB / GeoServer
dashboard → WebSocket / polling → realtime alerts
```

### 4.3 Luồng báo cáo
```
api(reporting) → DB + cache → CSV/PDF → email lãnh đạo
```

## 5. Ranh giới module & quy ước

- **Một bảng — một chủ**: chỉ module sở hữu được phép ghi; module khác đọc qua hàm helper hoặc view.
- **Schema thay đổi → migration có ghi chú** trong `CHANGELOG.md`.
- **Không gọi chéo qua HTTP nội bộ** trong cùng monolith — gọi trực tiếp hàm Python.
- **Event nội bộ** (chuẩn bị event-driven): khi cần, dùng pub/sub trong process (asyncio queue) hoặc Redis Streams; **không** dùng MQTT broker cho event nội bộ (broker dành cho field-layer).

## 6. Khi nào tách microservice

Tách khi xảy ra ít nhất 2 trong số:
- Khác biệt ngôn ngữ/runtime (ví dụ Camera-AI cần GPU + CUDA).
- Tải khác biệt rõ rệt (ingest UAV bursty vs API truy vấn).
- Cycle release khác (model AI deploy hằng tuần, monolith hằng tháng).
- Đội phụ trách khác (đội AI vs đội backend).

Ngược lại: giữ trong monolith — chi phí vận hành thấp hơn ở cấp Chi cục.

## 7. Quan sát (observability)

- Health endpoint `/api/v1/health`, `/health` cho từng service.
- Grafana dashboard: tỷ lệ alert, latency MQTT→DB, tỷ lệ ack, uptime.
- Log JSON ra stdout (Docker collect), khuyến khích thêm `request_id`/`station_id`.
- Khi có ngân sách: thêm Loki/Tempo hoặc OpenTelemetry collector.

## 8. Lộ trình kiến trúc

| Giai đoạn | Trọng tâm | Kết quả |
|-----------|----------|---------|
| 1 — Monolith ổn định (hiện tại) | Cảnh báo cảm biến + dashboard + simulator | Có thể demo ở Sóc Sơn |
| 2 — Tích hợp thật | Cảm biến thực, MQTT auth/TLS, Telegram/SMS | Pilot 3 trạm Sóc Sơn |
| 3 — Camera-AI | Tách `camera-ai` service GPU, event vào alert engine | Phát hiện khói/lửa qua camera |
| 4 — UAV | Module `drone`, mission planning, orthomosaic | Xác minh hiện trường |
| 5 — Đa cấp | Đồng bộ lên cấp tỉnh/cục, S3 backup | Báo cáo tự động lãnh đạo |
| 6 — Event-driven | Tách bus (Redis Streams/NATS), CDC từ DB | Mở rộng đa khu vực |
