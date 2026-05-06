# Changelog

Tất cả thay đổi đáng chú ý của dự án Wildfire Early Warning System được ghi lại tại đây.

Định dạng theo [Keep a Changelog](https://keepachangelog.com/vi/1.1.0/) và phiên bản theo [SemVer](https://semver.org/lang/vi/).

## [Unreleased]

### Added
- Tài liệu quy trình phát triển: `CONTRIBUTING.md`, `docs/dev-process.md`, `docs/development.md`, `docs/deployment.md`, `docs/architecture.md`, `docs/security.md`, `docs/runbook.md`.
- Templates GitHub: `pull_request_template.md`, issue templates (bug, feature, task), `CODEOWNERS`.
- GitHub Actions CI (`.github/workflows/ci.yml`): validate compose, lint/test Python services, build dashboard, build Docker images, kiểm tra link markdown.

## [0.1.0] - 2026-XX-XX

### Added
- Khởi tạo Docker Compose cho toàn bộ hệ thống cảnh báo sớm cháy rừng (API, AI service, dashboard, sensor simulator, MQTT, TimescaleDB, GeoServer, Grafana).
