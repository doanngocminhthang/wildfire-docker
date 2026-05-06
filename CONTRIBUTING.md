# Hướng dẫn đóng góp — Wildfire Early Warning System

Cảm ơn bạn đã đóng góp cho hệ thống cảnh báo sớm cháy rừng (Sóc Sơn & Thanh Hóa). Tài liệu này mô tả quy trình phát triển chuẩn cho mọi người tham gia: developer, AI/ML engineer, GIS specialist, DevOps, kiểm thử và đội triển khai tại địa phương.

## Mục lục
- [1. Trước khi bắt đầu](#1-trước-khi-bắt-đầu)
- [2. Chiến lược nhánh (branching)](#2-chiến-lược-nhánh-branching)
- [3. Quy ước commit](#3-quy-ước-commit)
- [4. Quy trình Pull Request](#4-quy-trình-pull-request)
- [5. Code review](#5-code-review)
- [6. Definition of Ready / Done](#6-definition-of-ready--done)
- [7. Module domain & ownership](#7-module-domain--ownership)
- [8. Bảo mật & dữ liệu nhạy cảm](#8-bảo-mật--dữ-liệu-nhạy-cảm)
- [9. Phát hành (release) & hotfix](#9-phát-hành-release--hotfix)

---

## 1. Trước khi bắt đầu

- Đọc [`README.md`](./README.md) để nắm kiến trúc tổng thể.
- Đọc [`docs/development.md`](./docs/development.md) để dựng môi trường local bằng Docker Compose.
- Đọc [`docs/architecture.md`](./docs/architecture.md) để hiểu các domain (stations, observations, incidents, alerts, GIS, camera-AI, drone, reporting).
- Tham khảo [`docs/deployment.md`](./docs/deployment.md) trước khi đụng vào cấu hình triển khai thực tế.

Mọi đóng góp phải bám sát mục tiêu: **giám sát sớm — cảnh báo nhanh — hỗ trợ kiểm lâm ra quyết định**. Tránh thêm tính năng vượt phạm vi nếu chưa thống nhất với chủ đầu tư (Chi cục Kiểm lâm Sóc Sơn / Thanh Hóa).

## 2. Chiến lược nhánh (branching)

Sử dụng mô hình **trunk-based với short-lived feature branches**:

| Nhánh | Mục đích | Ai được merge |
|-------|----------|---------------|
| `main` | Mã nguồn ổn định, sẵn sàng triển khai. Bảo vệ — chỉ merge qua PR. | Reviewer/maintainer |
| `feature/<scope>-<mô-tả-ngắn>` | Tính năng mới | Tác giả qua PR |
| `fix/<scope>-<mô-tả-ngắn>` | Sửa lỗi không khẩn cấp | Tác giả qua PR |
| `hotfix/<scope>-<mô-tả-ngắn>` | Sửa lỗi khẩn cấp trên production | Tác giả qua PR + fast-track review |
| `chore/<scope>-<mô-tả-ngắn>` | Việc nội bộ: CI, docs, dependency, refactor | Tác giả qua PR |
| `docs/<scope>-<mô-tả-ngắn>` | Tài liệu | Tác giả qua PR |

**Phạm vi (`scope`)** dùng tên domain hoặc service:
`api`, `ai`, `dashboard`, `simulator`, `mqtt`, `db`, `geoserver`, `grafana`, `infra`, `gis`, `alerts`, `incidents`, `camera-ai`, `drone`, `reporting`, `docs`.

Ví dụ:
- `feature/alerts-telegram-channel`
- `fix/api-mqtt-reconnect`
- `hotfix/db-migration-rollback`
- `chore/infra-update-compose-v2.31`

**Quy tắc:**
- Một PR = một mục tiêu rõ ràng. Nếu phạm vi quá lớn → tách nhỏ.
- Nhánh nên sống dưới 5 ngày làm việc; rebase thường xuyên trên `main`.
- Không commit thẳng vào `main` (kể cả maintainer, trừ tài liệu rất nhỏ).

## 3. Quy ước commit

Áp dụng [Conventional Commits](https://www.conventionalcommits.org/) viết bằng tiếng Việt hoặc tiếng Anh ngắn gọn (chọn một và giữ nhất quán trong PR):

```
<type>(<scope>): <mô tả ngắn, viết thường, không kết thúc bằng dấu chấm>

[thân mô tả – tùy chọn, giải thích "vì sao"]

[footer – tùy chọn: BREAKING CHANGE, refs #123]
```

**Type phổ biến:** `feat`, `fix`, `refactor`, `perf`, `test`, `docs`, `chore`, `build`, `ci`, `style`, `revert`.

Ví dụ:
- `feat(alerts): thêm kênh thông báo Telegram cho cảnh báo Critical`
- `fix(api): xử lý reconnect khi MQTT broker mất kết nối`
- `docs(deployment): cập nhật quy trình backup TimescaleDB`
- `chore(ci): thêm bước validate docker compose config`

## 4. Quy trình Pull Request

1. **Đồng bộ trước khi push**
   ```bash
   git fetch origin
   git rebase origin/main
   ```
2. **Mở PR** vào `main` theo template `.github/pull_request_template.md`.
3. **Tự kiểm tra** trước khi yêu cầu review:
   - PR có mô tả rõ "what / why / how to test".
   - Đã chạy `docker compose config` thành công.
   - Đã chạy lint/test cho service liên quan (xem `docs/development.md`).
   - Không kèm secrets, file `.env`, model lớn (>10MB), dữ liệu thực tế của người dùng.
4. **Tag reviewer** theo bảng [ownership](#7-module-domain--ownership).
5. **Phản hồi review** trong vòng 1 ngày làm việc.
6. **Merge**: chỉ reviewer/maintainer được bấm merge. Sử dụng **Squash merge** mặc định để giữ lịch sử `main` sạch. Dùng **Merge commit** chỉ khi PR cố ý có nhiều commit có ý nghĩa lịch sử (ví dụ migration).
7. **Sau khi merge**: xóa nhánh, đóng issue liên quan.

## 5. Code review

**Tiêu chí bắt buộc reviewer kiểm tra:**
- Tính đúng đắn về domain (đặc biệt: ngưỡng cảnh báo, công thức tính rủi ro, ràng buộc GIS).
- An toàn dữ liệu cảm biến và bản đồ (không log thông tin nhạy cảm, không expose key).
- Khả năng triển khai trong môi trường mạng kém (kiểm lâm thường ở vùng sâu): timeout, retry, batching MQTT.
- Migration DB tương thích lùi; có script rollback hoặc kế hoạch rollback.
- Test cho logic nghiệp vụ mới (đặc biệt alert engine, AI inference, GIS query).
- Tài liệu cập nhật (README, docs/, CHANGELOG nếu có).

**Mức độ yêu cầu:**
- PR thường: **1 reviewer** đủ điều kiện.
- PR chạm vào `services/api/app/services/alert_engine`, `services/ai-service`, schema DB, hoặc cấu hình triển khai: **2 reviewer** (1 domain + 1 platform/DevOps).
- Hotfix production: **1 reviewer** + thông báo trên kênh vận hành sau khi merge.

**Phản hồi review** dùng quy ước nhẹ:
- `nit:` — đề xuất nhỏ, không bắt buộc.
- `q:` — câu hỏi để hiểu rõ.
- `must:` — bắt buộc sửa trước khi merge.
- `praise:` — ghi nhận đoạn code tốt (khuyến khích!).

## 6. Definition of Ready / Done

### Definition of Ready (DoR) — issue/task sẵn sàng làm
- Có mô tả nghiệp vụ rõ ràng, lý do và giá trị.
- Đã xác định domain/service ảnh hưởng.
- Có tiêu chí chấp nhận (acceptance criteria) đo lường được.
- Phụ thuộc dữ liệu/thiết bị/quyền truy cập đã sẵn sàng (ví dụ: cần GeoTIFF nào, MQTT topic nào, key gì).
- Đã ước lượng dung lượng (S/M/L) và rủi ro.

### Definition of Done (DoD) — task hoàn thành
- Code đã merge vào `main`.
- CI xanh: lint + test + `docker compose config` + build images thay đổi.
- Tests cho logic mới (unit hoặc integration ở mức tối thiểu).
- Tài liệu cập nhật: README/docs/.env.example/migration notes nếu cần.
- Đã chạy thử end-to-end bằng `make dev` ít nhất 1 lần với simulator.
- Đã ghi chú vào `CHANGELOG.md` (nếu PR thuộc loại `feat`, `fix`, `BREAKING CHANGE`).
- Không để lại `TODO` không có issue tracking đi kèm.

## 7. Module domain & ownership

| Domain / Service | Đường dẫn chính | Người phụ trách (ví dụ) |
|------------------|-----------------|--------------------------|
| Stations & Observations | `services/api/app/models`, `services/api/app/routers/sensors*` | Backend lead |
| Alerts & Notification | `services/api/app/services/alert_engine*`, `services/api/app/routers/alerts*` | Backend lead + đội vận hành |
| Camera-AI / Computer Vision | `services/ai-service` | AI/ML lead |
| Drone / UAV | (tương lai) `services/drone-*` | UAV lead |
| GIS / Map | `config/geoserver`, dashboard map components | GIS lead |
| Reporting / Audit | API reporting routes, Grafana dashboards | BI/analyst |
| Dashboard UI | `services/dashboard` | Frontend lead |
| Simulator & test data | `services/sensor-simulator` | QA |
| Infra / DevOps | `docker-compose.yml`, `config/`, `.github/workflows`, scripts | DevOps lead |

> Ghi chú: tên cụ thể nên được điền bằng GitHub handle trong `CODEOWNERS` khi đội ổn định.

## 8. Bảo mật & dữ liệu nhạy cảm

- **Không bao giờ commit** file `.env`, mật khẩu, private key, dữ liệu cảm biến gắn với cá nhân, ảnh viễn trắc bản quyền.
- Mọi giá trị trong `.env.example` chỉ là **placeholder**. Production phải đổi tất cả password/secret.
- Dùng `git secrets` hoặc tự kiểm tra `git diff` trước khi push.
- Nếu lỡ commit secret: thông báo ngay, **không** chỉ revert — phải xoay (rotate) secret, dùng `git filter-repo`/BFG để xóa khỏi lịch sử.
- Báo cáo lỗ hổng bảo mật theo [`docs/security.md`](./docs/security.md) (nếu chưa có, gửi email tới maintainer).
- Tham khảo [Production Checklist](./README.md#production-checklist) và [`docs/deployment.md`](./docs/deployment.md).

## 9. Phát hành (release) & hotfix

- Phát hành theo lịch (đề xuất 2 tuần/lần) hoặc theo cột mốc tích hợp với kiểm lâm.
- Sử dụng tag dạng [SemVer](https://semver.org/lang/vi/): `vMAJOR.MINOR.PATCH`. Ví dụ: `v0.3.0`.
- Quy trình tag:
  1. Đảm bảo `main` xanh và đã smoke test với `make dev`.
  2. Cập nhật `CHANGELOG.md`.
  3. `git tag -a vX.Y.Z -m "Release vX.Y.Z"` rồi `git push origin vX.Y.Z`.
  4. Tạo GitHub Release đính kèm changelog.
  5. Triển khai theo [`docs/deployment.md`](./docs/deployment.md).
- **Hotfix**: nhánh từ tag production gần nhất, fix tối thiểu, tag `vX.Y.(Z+1)`, merge ngược về `main`.

---

Mọi câu hỏi về quy trình: mở issue gắn nhãn `process` hoặc liên hệ maintainer.
