# Session handoff — 04

## Trạng thái

- F003 **done**; F004 **in progress**.
- Có scaffold FastAPI + SQLite + `/healthz`; chưa có upload/QC/pipeline.
- Env: Python 3.12.16, pixi, pypgx 0.27.0, pandas 2.3.3.

## Đã hoàn thành

- `src/pharmcow/settings.py`, `db.py`, `models.py`, `api/app.py`.
- `GET /healthz`, DB init, SQLite WAL/foreign keys.
- `ruff.toml`, `pytest.ini`, 3 test pass.

## Việc tiếp theo

1. Viết panel catalog loader.
2. Thêm upload endpoint + lưu VCF.
3. QC gate + error codes.
4. Tests cho unphased/missing/no index/unknown assembly.

## Lệnh đã chạy

```bash
./init.sh
pixi run check
pixi run serve   # GET /healthz -> 200
```

## Blocker / câu hỏi mở

- 5 câu hỏi trong `AGENTS.md` §8.
- Không có blocker kỹ thuật.
