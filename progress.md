# Progress

- **Session:** 04
- **Phase:** code — F003 done, F004 bắt đầu
- **Active feature:** `F004`

## Đã xong F003

- `ruff.toml`, `pytest.ini`.
- `src/pharmcow/`:
  - `settings.py` (PHARMCOW_* env, SQLite/Postgres URL)
  - `db.py` (SQLite WAL/foreign keys, `init_db`)
  - `models.py` (`runs`, `samples`, `reports`, JSON/JSONB)
  - `api/app.py` (`GET /healthz`, lifespan init DB)
- Tests: `tests/unit/test_db.py`, `tests/integration/test_health.py`.
- Verified: `pixi run check` → 3 passed; `GET /healthz` → 200; `pixi run serve` smoke OK.

## Đang làm — F004

1. Panel catalog loader (`src/pharmcow/catalogs/panels.csv`).
2. Tạo fixture synthetic + ghi nguồn public (xem `docs/engineering/test-data.md`).
3. Upload VCF + index endpoint.
4. QC gate: no index, assembly, unphased, missing, sample count, empty.
5. Error code + tests cho từng case.

## Tiếp theo

- F004 done → F005 pypgx adapter 1 gene.

## Evidence

- `./init.sh` → docs ok; pixi install; check 3 passed.
- `pixi run serve` → `GET /healthz` 200.
- `PRAGMA foreign_keys=1`; tables `runs/samples/reports`.
