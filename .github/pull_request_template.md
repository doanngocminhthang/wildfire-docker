# Tóm tắt

<!-- Mô tả ngắn: thay đổi gì, tại sao? Liên kết issue: Closes #123 -->

## Loại thay đổi
- [ ] feat — tính năng mới
- [ ] fix — sửa lỗi
- [ ] refactor — không đổi hành vi
- [ ] perf — cải thiện hiệu năng
- [ ] docs — tài liệu
- [ ] chore / build / ci
- [ ] BREAKING CHANGE

## Phạm vi (scope)
<!-- Đánh dấu service/domain bị ảnh hưởng -->
- [ ] api
- [ ] ai-service
- [ ] dashboard
- [ ] sensor-simulator
- [ ] mqtt / mosquitto
- [ ] timescaledb / schema
- [ ] geoserver / GIS
- [ ] grafana / monitoring
- [ ] infra / docker-compose
- [ ] docs

## Cách kiểm thử (Testing)
<!-- Liệt kê bước cụ thể để reviewer tự verify -->
1. `cp .env.example .env`
2. `make dev`
3. …

## Checklist (Definition of Done)
- [ ] Đã rebase trên `main` mới nhất.
- [ ] `docker compose config -q` xanh.
- [ ] Đã build các service thay đổi: `docker compose build <svc>`.
- [ ] Lint/test cho service liên quan đã chạy (mô tả ở mục Testing).
- [ ] Đã smoke test bằng `make dev` + `make health`.
- [ ] Cập nhật tài liệu (`README.md`, `docs/`, `.env.example`) khi cần.
- [ ] Cập nhật `CHANGELOG.md` cho `feat`/`fix`/`BREAKING CHANGE`.
- [ ] Không kèm secret, file `.env`, dữ liệu thực, model > 10MB.
- [ ] Migration DB (nếu có) đi kèm ghi chú rollback.

## Ảnh chụp / log (tùy chọn)
<!-- Dán ảnh dashboard, log API, output curl... -->

## Ghi chú reviewer
<!-- Vùng cần để ý đặc biệt, giả định, rủi ro -->
