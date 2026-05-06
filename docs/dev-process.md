# Quy trình phát triển — tổng quan

Tài liệu này tóm tắt vòng đời phát triển từ ý tưởng → release, là điểm vào (entry point) cho cộng tác viên mới.

```
ý tưởng / yêu cầu thực địa
        │
        ▼
   GitHub Issue   ── (template: bug / feature / task)
        │
        ▼
  Refinement & DoR  ── (xem CONTRIBUTING.md § 6)
        │
        ▼
  Nhánh feature/fix/chore
        │
        ▼
  Code + Test local (make dev)
        │
        ▼
  Pull Request → CI xanh → Review → Merge squash
        │
        ▼
  main ổn định → smoke test trên staging
        │
        ▼
  Tag vX.Y.Z + GitHub Release + CHANGELOG
        │
        ▼
  Triển khai production (xem docs/deployment.md)
        │
        ▼
  Vận hành & quan sát → vòng lặp tiếp
```

## Vai trò chính

| Vai trò | Trách nhiệm |
|---------|-------------|
| Product / Domain (kiểm lâm) | Đặt yêu cầu, ưu tiên, nghiệm thu nghiệp vụ |
| Backend / API lead | Logic alert, schema DB, MQTT consumer |
| AI/ML lead | Mô hình rủi ro cháy, camera-AI |
| GIS lead | GeoServer, layer bản đồ, truy vấn không gian |
| Frontend lead | Dashboard Next.js, UX cho cán bộ trực |
| DevOps lead | Compose, CI/CD, backup, triển khai server |
| QA / Vận hành | Simulator, smoke test, runbook |

## Cadence đề xuất

- **Daily standup ngắn** (15 phút) hoặc text status.
- **Sprint 2 tuần** + demo cho người dùng kiểm lâm cuối sprint.
- **Release** khớp với cuối sprint nếu có thay đổi chạm production.
- **Retrospective** cuối sprint, lưu ghi chú vào `docs/retros/` (tùy chọn).

## Liên kết tham chiếu

- Đóng góp & PR flow: [`CONTRIBUTING.md`](../CONTRIBUTING.md)
- Dựng môi trường local: [`docs/development.md`](./development.md)
- Triển khai & vận hành: [`docs/deployment.md`](./deployment.md)
- Kiến trúc & domain: [`docs/architecture.md`](./architecture.md)
- Bảo mật: [`docs/security.md`](./security.md)
- Runbook sự cố: [`docs/runbook.md`](./runbook.md)
- Lịch sử thay đổi: [`CHANGELOG.md`](../CHANGELOG.md)
