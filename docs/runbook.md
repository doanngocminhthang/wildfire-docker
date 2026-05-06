# Runbook sự cố vận hành

> Dùng khi production có cảnh báo bất thường. Mục tiêu: khôi phục dịch vụ trong < 30 phút và bảo toàn log để hậu kiểm.

## Quy ước mức độ
- **SEV-1**: mất hoàn toàn cảnh báo cháy / dashboard không truy cập được trên 5 phút.
- **SEV-2**: 1 thành phần lỗi nhưng cảnh báo vẫn hoạt động (ví dụ Grafana down).
- **SEV-3**: lỗi nhỏ, không ảnh hưởng nghiệp vụ.

Phản hồi:
| SEV | Trong giờ | Ngoài giờ |
|-----|-----------|-----------|
| 1 | <5 phút | <15 phút (gọi on-call) |
| 2 | <30 phút | sáng hôm sau |
| 3 | trong sprint | — |

## 1. Dashboard / API không truy cập được
```bash
ssh forester@server
cd /opt/wildfire-docker
docker compose ps
make health
docker compose logs --tail=200 api dashboard
```
- Container `Exited`: `docker compose up -d <service>`; nếu loop crash → xem log lỗi cấu hình `.env`.
- Healthy nhưng vẫn 502: kiểm tra reverse proxy (`nginx -t`, `systemctl status nginx`).

## 2. Không nhận được dữ liệu cảm biến
```bash
docker compose logs --tail=200 mosquitto api
docker compose exec mosquitto mosquitto_sub -h localhost -t 'wildfire/#' -v
```
- Broker không có message: vấn đề ở field-layer (sensor/4G/LoRa).
- Có message nhưng API không insert: kiểm tra `make logs-api`, có lỗi DB? → xem § 3.

## 3. Database lỗi
```bash
docker compose ps timescaledb
docker compose logs --tail=200 timescaledb
docker compose exec timescaledb pg_isready -U wildfire
df -h         # đầy đĩa?
```
- Đầy đĩa: xóa log Docker (`docker system prune`), giảm retention hypertable.
- Corrupt: dừng app (`docker compose stop api ai-service dashboard`), restore theo `docs/deployment.md` § 6.

## 4. Cảnh báo sai (false alert)
- Không xóa dữ liệu! → mark `incidents.status = false_alarm` qua API.
- Mở issue `incident-review` ghi nhận để hiệu chỉnh ngưỡng / model.

## 5. Không có cảnh báo dù dữ liệu nguy hiểm
- Kiểm tra `ai-service` `/health` và `/model/info`.
- Kiểm tra log alert engine có exception nào bị nuốt không.
- Nếu nghi ngờ logic: chạy cùng dữ liệu trên simulator để tái hiện.

## 6. Hậu kiểm (postmortem)
Sau mọi SEV-1/2:
1. Viết file `docs/retros/YYYY-MM-DD-<slug>.md`.
2. Ghi: timeline, nguyên nhân, ảnh hưởng, hành động khắc phục, hành động phòng ngừa, chủ trì.
3. Mở issue cho từng action item, gắn nhãn `postmortem`.
