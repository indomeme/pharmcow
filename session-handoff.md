# Session handoff — 02

## Trạng thái

- Giai đoạn **docs**; WP1 xong.
- Scope đã chốt theo **panel dược chất**; MVP = panel `antidepressants`
  (12 dược chất, gene `CYP2D6` + `CYP2C19`).
- `F002` đang active: architecture/ADRs/contracts còn lại.
- Env: Python 3.12.16, pypgx 0.27.0, pandas 2.3.3, pysam 0.24.1, bcftools 1.25.
- Skills project-level: `fastapi`, `htmx`, `pytest-coverage` (xem `AGENTS.md` §3.1).
- `pixi.toml`/`pixi.lock` đã có, env đã cài; chưa có `src/`/`tests/`.

## Đã hoàn thành trong phiên

- Cập nhật PLAN/PRD theo panel.
- Thêm `docs/contracts/panel-catalog.md` (schema + 12 dòng CSV mẫu).
- Cập nhật `AGENTS.md`, `feature_list.json`, `progress.md`, README, docs index.
- Panel catalog: 5 SSRI + 7 TCA; 2 gene; source `pypgx==0.27.0`.

## Việc tiếp theo

1. Viết 3–4 ADR ngắn trong `docs/architecture/adr/`.
2. Viết `docs/contracts/star-csv.md`, `report-json.md`, `database.md`.
3. Viết `docs/engineering/testing.md`, `runbook.md`.
4. Chuyển `F002` → `done`, mở `F003` (scaffold FastAPI + SQLite + `/healthz`).

## Lệnh đã chạy

```bash
./init.sh
```

Kết quả: `docs ok`; `pixi env ready`; bỏ qua `pixi run check` vì chưa có `src/`/`tests/`.

## Blocker / câu hỏi mở

- 5 câu hỏi trong `AGENTS.md` §8 (filter CPIC, history, multi-sample, not-callable reason, multi-panel).
- Không có blocker kỹ thuật.

## Ghi chú

- Không commit `.xlsx`/DATN/VCF/PDF.
- Giữ pypgx 0.27 public, pandas < 3, VCF phased-only, không HLA/CNV/clinical.
