# Hướng dẫn bảo mật

## 1. Phạm vi
Áp dụng cho mã nguồn, hạ tầng Docker, cấu hình MQTT/DB/GeoServer/Grafana, dữ liệu cảm biến và mọi tích hợp bên ngoài (Telegram, SMS, ảnh viễn trắc).

## 2. Nguyên tắc
- **Least privilege**: mỗi service dùng credential riêng, chỉ quyền tối thiểu.
- **Defense in depth**: HTTPS + auth + firewall + audit log.
- **Secrets không nằm trong git**: dùng `.env` (gitignored), hoặc secret manager.
- **Cập nhật định kỳ**: image base, dependency Python/Node mỗi quý.

## 3. Báo cáo lỗ hổng
- Không mở issue công khai cho lỗ hổng nghiêm trọng.
- Liên hệ maintainer qua kênh nội bộ (Telegram/Zalo nhóm dự án) hoặc email maintainer.
- Cung cấp: bước tái hiện, ảnh hưởng ước tính, phiên bản, log liên quan.

## 4. Danh mục kiểm tra trước khi public/triển khai
- [ ] Đổi mọi password mặc định trong `.env`.
- [ ] MQTT: `allow_anonymous false`, có file `passwd`, TLS cổng 8883.
- [ ] DB: không expose 5432 ra Internet; chỉ kết nối từ network Docker.
- [ ] GeoServer: đổi `admin/geoserver`, tắt service không dùng.
- [ ] Grafana: tắt sign-up, đổi admin, bật 2FA nếu hỗ trợ.
- [ ] Reverse proxy + HTTPS (Let's Encrypt).
- [ ] Backup được mã hóa khi đẩy lên S3.
- [ ] Audit log cho thao tác nhạy cảm: ack alert, xuất báo cáo, sửa station.
- [ ] CORS API giới hạn theo domain dashboard.
- [ ] Dependency scan định kỳ (`pip-audit`, `npm audit`).

## 5. Xử lý dữ liệu cảm biến
- Toạ độ trạm là dữ liệu công khai cấp xã, nhưng vị trí tổ tuần tra/UAV là **nội bộ**.
- Báo cáo gửi lãnh đạo không kèm ảnh nhân sự nhận diện được.
- Lưu trữ dữ liệu ≤ 1 năm trong hệ thống chính, đẩy archive nếu cần.

## 6. Sự cố
1. Cô lập (đóng cổng, rotate secret).
2. Bảo toàn log (tránh `docker compose down -v`).
3. Thông báo trong vòng 24 giờ cho maintainer & kiểm lâm.
4. Hậu kiểm: viết postmortem trong `docs/retros/` (nguyên nhân, biện pháp).
