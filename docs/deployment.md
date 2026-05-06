# Hướng dẫn triển khai — Wildfire Early Warning System

Tài liệu này dành cho đội DevOps và đội triển khai tại Chi cục Kiểm lâm Sóc Sơn / Thanh Hóa. Nó mô tả vòng đời môi trường, quy trình cập nhật server, sao lưu, khôi phục và rollback.

## 1. Mô hình môi trường

| Môi trường | Mục đích | Nguồn mã | Dữ liệu |
|------------|---------|----------|---------|
| `local` | Lập trình viên cá nhân | Nhánh đang làm | Simulator |
| `staging` | Kiểm thử tích hợp, demo nội bộ | Nhánh `main` (auto/manually triển khai) | Dữ liệu simulator + một phần thực tế |
| `production` | Vận hành tại trạm kiểm lâm | Tag `vX.Y.Z` đã release | Dữ liệu cảm biến thực, tích hợp Telegram/SMS |

**Nguyên tắc:**
- Không bao giờ triển khai `production` từ nhánh chưa tag.
- Mọi thay đổi production đi qua staging tối thiểu 24 giờ (hoặc sau hotfix → ngược về main).
- Backup TimescaleDB và GeoServer trước mọi lần update.

## 2. Yêu cầu hạ tầng production

| Thành phần | Cấu hình tối thiểu | Khuyến nghị |
|------------|-------------------|-------------|
| Server (1 node) | 4 vCPU, 8 GB RAM, 100 GB SSD | 8 vCPU, 16 GB RAM, 200 GB SSD |
| OS | Ubuntu 22.04 LTS | Ubuntu 24.04 LTS |
| Docker | 24.x + Compose V2 | 27.x |
| Mạng | Có IP tĩnh hoặc DNS động; mở 80/443 ra ngoài | + VPN cho admin |
| Reverse proxy | nginx hoặc Traefik (HTTPS) | Traefik + Let's Encrypt |
| Backup | Disk ngoài hoặc S3-compatible | S3 + lifecycle |
| Monitoring | Grafana nội bộ | + Uptime Kuma |

## 3. Quy trình triển khai lần đầu

```bash
# 1. Chuẩn bị server
ssh forester@server.example.vn
sudo apt update && sudo apt install -y git curl

# 2. Cài Docker (theo docs.docker.com)
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker $USER && newgrp docker

# 3. Lấy mã nguồn theo tag release
git clone https://github.com/doanngocminhthang/wildfire-docker.git
cd wildfire-docker
git checkout vX.Y.Z

# 4. Cấu hình môi trường
cp .env.example .env
${EDITOR:-nano} .env
#   - Đổi POSTGRES_PASSWORD, GEOSERVER_ADMIN_PASSWORD, GRAFANA_PASSWORD
#   - Đổi cổng nếu trùng dịch vụ khác
#   - DEBUG=false

# 5. Khởi động (không bật simulator)
make start

# 6. Kiểm tra sức khỏe
make health
docker compose ps

# 7. Cấu hình reverse proxy + HTTPS
#    Map: dashboard.<domain>     -> :3000
#         api.<domain>           -> :8000
#         grafana.<domain>       -> :3001
#         geoserver.<domain>     -> :8080
#    Bật HTTP→HTTPS redirect.

# 8. Cấu hình firewall
sudo ufw allow 22,80,443/tcp
sudo ufw deny 5432,1883,3000,3001,8000,8001,8080/tcp   # chỉ qua reverse proxy
sudo ufw enable
```

## 4. Quy trình cập nhật phiên bản (zero-light-downtime)

> Áp dụng khi có version mới đã được test trên staging.

```bash
cd /opt/wildfire-docker
git fetch --tags

# 1. Backup trước (xem § 6)
./ops/backup.sh                # nếu có script; hoặc dùng lệnh ở § 6

# 2. Đối chiếu thay đổi
git log --oneline vX.Y.Z..vX.Y.(Z+1)
cat CHANGELOG.md

# 3. Cập nhật mã
git checkout vX.Y.(Z+1)

# 4. Đối chiếu .env.example với .env
diff .env .env.example | less       # bổ sung biến mới nếu có

# 5. Pull/build images mới
docker compose pull
docker compose build

# 6. Áp dụng migration DB (nếu có ghi chú trong CHANGELOG)
#    Hiện tại: SQL idempotent trong config/timescaledb/init.sql
#    Nếu có script riêng: chạy trong container DB:
# docker compose exec timescaledb psql -U wildfire -d wildfire_db -f /tmp/migration.sql

# 7. Restart cuốn chiếu (theo thứ tự: db -> mqtt -> api/ai -> dashboard/grafana)
docker compose up -d --no-deps timescaledb mosquitto
docker compose up -d --no-deps api ai-service
docker compose up -d --no-deps dashboard grafana geoserver

# 8. Smoke test
make health
curl -f https://api.<domain>/api/v1/health
```

## 5. Rollback

Nếu phát hiện lỗi nghiêm trọng sau update:

```bash
# 1. Quay về tag trước đó
git checkout vX.Y.Z

# 2. Restore DB nếu schema đã đổi không tương thích lùi
gunzip -c /var/backups/wildfire/db-YYYY-MM-DD.sql.gz | \
  docker compose exec -T timescaledb psql -U wildfire -d wildfire_db

# 3. Rebuild + restart
docker compose pull
docker compose build
docker compose up -d
make health
```

> Để rollback dễ: mọi migration phải có script ngược (down) hoặc viết theo nguyên tắc additive (chỉ thêm cột/bảng, không drop trong cùng release).

## 6. Sao lưu (backup)

### 6.1 TimescaleDB
```bash
mkdir -p /var/backups/wildfire
docker compose exec -T timescaledb \
  pg_dump -U wildfire -d wildfire_db \
  | gzip > /var/backups/wildfire/db-$(date +%F).sql.gz
```

### 6.2 GeoServer (data_dir)
```bash
docker run --rm \
  -v wf-geoserver-data:/data \
  -v /var/backups/wildfire:/backup \
  alpine tar czf /backup/geoserver-$(date +%F).tar.gz -C / data
```

### 6.3 Mô hình AI
```bash
docker run --rm \
  -v wf-ai-models:/models \
  -v /var/backups/wildfire:/backup \
  alpine tar czf /backup/ai-models-$(date +%F).tar.gz -C / models
```

### 6.4 Cron tự động
```cron
# /etc/cron.d/wildfire-backup
0 2 * * *  forester  cd /opt/wildfire-docker && ./ops/backup.sh >> /var/log/wildfire-backup.log 2>&1
0 3 * * 0  forester  find /var/backups/wildfire -name '*.gz' -mtime +30 -delete
```

> Khuyến nghị: đẩy backup lên S3-compatible (MinIO/Wasabi) bằng `rclone` để tránh mất khi server hỏng.

## 7. Khôi phục thảm họa (DR)

1. Dựng server mới theo § 3.
2. Kéo cùng tag release đang chạy ở production cũ.
3. Restore TimescaleDB từ bản backup gần nhất (§ 6.1).
4. Restore GeoServer `data_dir` (§ 6.2) **trước khi** start container GeoServer; nếu container đã chạy: `docker compose down geoserver`, restore volume, start lại.
5. Restore mô hình AI nếu cần (§ 6.3).
6. Cập nhật DNS / reverse proxy.
7. Xác nhận với đội kiểm lâm rằng cảnh báo đã quay lại (kiểm tra Grafana + smoke test).

## 8. Vận hành hàng ngày

| Việc | Tần suất | Lệnh / nguồn |
|------|----------|--------------|
| Kiểm tra container health | mỗi 15 phút (alert) | `docker compose ps`, Grafana |
| Kiểm tra log lỗi | hàng ngày | `docker compose logs --since 24h | grep -Ei "error|critical"` |
| Kiểm tra dung lượng disk | hàng tuần | `df -h`, `docker system df` |
| Backup | hàng ngày | xem § 6 |
| Cập nhật bảo mật OS | hàng tháng | `unattended-upgrades` |
| Train lại model AI | theo mùa | xem `services/ai-service/train_model.py` |
| Đồng bộ thời gian | NTP luôn bật | `timedatectl` |

## 9. Bảo mật triển khai

- Đổi tất cả mật khẩu mặc định.
- Bật MQTT authentication (`allow_anonymous false`, file `passwd` có hash bcrypt).
- TLS cho MQTT (cổng 8883) khi tích hợp cảm biến thật.
- Reverse proxy + HTTPS (Let's Encrypt).
- Hạn chế truy cập admin (Grafana, GeoServer, DB) theo IP nội bộ/VPN.
- Bật log audit cho thao tác nhạy cảm: ack cảnh báo, sửa trạm, xuất báo cáo.
- Cập nhật image image base mỗi quý (timescaledb, mosquitto, geoserver).

## 10. Liên hệ vận hành

- DevOps lead: <điền>
- On-call kiểm lâm Sóc Sơn / Thanh Hóa: <điền số điện thoại nội bộ>
- Kênh sự cố: <điền – Telegram/Slack/Zalo group>

> Khi có sự cố production: theo runbook tại [`docs/runbook.md`](./runbook.md).
