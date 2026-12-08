# Session handoff — 03

## Trạng thái

- F002 **done**; F003 **in progress**.
- Chưa có `src/`/`tests/`; môi trường pixi đã sẵn sàng.
- Python 3.12.16, pypgx 0.27.0, pandas 2.3.3, pysam 0.24.1, bcftools 1.25.

## Đã hoàn thành

- 4 ADR: pypgx public/phased-only, process model, storage, report contract.
- Contracts: `star-csv.md`, `report-json.md`, `database.md`.
- Engineering: `testing.md`, `runbook.md`.
- Cập nhật `docs/README.md`, `feature_list.json`, `AGENTS.md`.

## Việc tiếp theo

1. Tạo `ruff.toml`, `pytest.ini`.
2. Scaffold `src/pharmcow/`: `settings.py`, `db.py`, `models.py`, `api/app.py`.
3. Thêm `GET /healthz`, khởi tạo SQLite, `tests/test_health.py`.
4. Chạy `pixi run check`, cập nhật state, commit.

## Lệnh đã chạy

```bash
./init.sh
# docs ok
# pixi env ready; code not scaffolded yet (F003)
```

## Blocker / câu hỏi mở

- 5 câu hỏi trong `AGENTS.md` §8.
- Không có blocker kỹ thuật.
