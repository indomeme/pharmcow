# Progress

- **Session:** 09
- **Phase:** code — F008 done, F009 bắt đầu
- **Active feature:** `F009`

## Đã xong F008

- `src/pharmcow/report/build.py`: report JSON canonical.
- `src/pharmcow/report/render.py`: HTML + PDF A4.
- Template: gene table, drug table nhóm theo CPIC level, limitations, disclaimer.
- PDF mẫu: **2 trang A4**.
- 29 test pass.

## Đang làm — F009

1. `jobs/runner.py`: nối QC → panel → CPIC → report.
2. API status/report routes.
3. UI htmx: upload, panel, progress, report viewer.

## Tiếp theo

- F009 done → F010 test/Docker/Postgres.

## Evidence

- `pixi run check` → **29 passed**.
- `render_report` → `S1.html` + `S1.pdf` (22 KB, A4, 2 trang).
- Report có `CPIC level`, disclaimer, limitations.
