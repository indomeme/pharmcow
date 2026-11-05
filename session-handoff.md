# Session handoff — 01

## Trạng thái

- Dự án đang ở giai đoạn **docs**.
- WP1 xong; `F002` (architecture/contracts) là feature active.
- Chưa có code, chưa có `pyproject.toml`.

## Đã hoàn thành trong phiên

- Bộ docs WP1: `docs/PLAN.md`, `docs/product/prd.md`,
  `docs/domain/pgx.md`, `docs/domain/vcf-input.md`.
- Agent harness: `AGENTS.md`, `feature_list.json`, `progress.md`,
  `session-handoff.md`, `init.sh`, `CLAUDE.md`.
- Repo hygiene: `.gitignore`, `.editorconfig`, `README.md`.

## Việc tiếp theo (1–3 bước)

1. Viết `docs/architecture/overview.md` + 3–4 ADR ngắn.
2. Viết `docs/contracts/` (star CSV, report JSON, database).
3. Cập nhật `feature_list.json`: `F002` → `done`, mở `F003`.

## Lệnh đã chạy / cần chạy

```bash
./init.sh
```

- Hiện `init.sh` chỉ kiểm tra docs vì chưa có `pyproject.toml`.
- Sau `F003`, `init.sh` sẽ chạy `uv sync`, `ruff`, `pytest`.

## Blocker / câu hỏi mở

- 4 câu hỏi trong `AGENTS.md` §8 và `progress.md` vẫn chưa chốt.
- Không có blocker kỹ thuật tại thời điểm bàn giao.

## Ghi chú cho phiên sau

- Đọc `AGENTS.md` trước; sau đó `progress.md` và file này.
- Không commit file `.xlsx`/DATN/VCF/PDF.
- Giữ nguyên các quyết định: pypgx 0.27 public, VCF phased-only, pandas < 3,
  không HLA/CNV, không clinical.
