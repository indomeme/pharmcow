# Progress

- **Session:** 03
- **Phase:** scaffold — F002 đã xong, bắt đầu F003
- **Active feature:** `F003` (xem `feature_list.json`)

## Đã xong trong F002

- `docs/architecture/overview.md` — cấu trúc codebase MVP.
- 4 ADR:
  - `0001-public-pypgx-phased-only.md`
  - `0002-process-model.md`
  - `0003-storage.md`
  - `0004-report-contract.md`
- Contracts:
  - `panel-catalog.md`
  - `star-csv.md`
  - `report-json.md`
  - `database.md`
- Engineering:
  - `testing.md`
  - `runbook.md`

## Đang làm — F003

1. `ruff.toml`, `pytest.ini`.
2. `src/pharmcow/` scaffold: `settings.py`, `db.py`, `models.py`, `api/app.py`.
3. `GET /healthz` + SQLite init.
4. `tests/test_health.py`; `pixi run check`.

## Tiếp theo

1. Hoàn tất scaffold F003, chuyển F003 → done.
2. F004: upload + QC gate.

## Evidence

- `./init.sh` → docs ok; pixi env ready.
- `pixi run python --version` → 3.12.16.
- `pypgx` tables 724/518; `pytest-cov` 7.1.0.
- Chưa có `src/`/`tests/`.

## Blockers / câu hỏi mở

1. Filter report theo CPIC level trong MVP?
2. Lưu lịch sử run hay xóa sau khi tải PDF?
3. UI 1 sample hay nhiều sample/lần?
4. Phân biệt lý do `not callable`?
5. Một run 1 panel hay nhiều panel?
