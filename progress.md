# Progress

- **Session:** 10
- **Phase:** code — F009 done, F010 bắt đầu
- **Active feature:** `F010`

## Đã xong F009

- `jobs/runner.py`: chạy nền QC → panel → CPIC → report; reset stale runs.
- API: `GET /runs/{id}`, `/status`, `/status-fragment`, report HTML/PDF.
- UI htmx: form upload + drag/drop, run page, timeline, report links.
- End-to-end test: upload → done → report/PDF/UI.
- 29 test pass.

## Đang làm — F010

1. Dockerfile + `.dockerignore`.
2. Kiểm tra Postgres switch (`PHARMCOW_DATABASE_URL`).
3. Test/lint/docs hardening, README/runbook updates.
4. Demo rehearsal prep.

## Tiếp theo

- F010 done → demo rehearsal.

## Evidence

- `pixi run check` → **29 passed**.
- End-to-end: upload → `/runs/{id}` done; HTML report + PDF; UI status.
- PDF A4 2 trang.
