# Session handoff — 05

## Trạng thái

- F004 **done**; F005 **in progress**.
- Đã có upload + QC; chưa có pypgx/CPIC/report/UI.
- Env: Python 3.12.16, pixi, pypgx 0.27.0.

## Đã hoàn thành

- `src/pharmcow/catalogs/` (panels.csv + loader).
- `src/pharmcow/star/qc.py`.
- `POST /runs` + lưu VCF/index + Run/Sample.
- Tests: 18 pass.

## Việc tiếp theo

1. `src/pharmcow/star/pypgx_runner.py`: chạy pypgx 1 gene.
2. `src/pharmcow/star/parse.py`: results.zip → star.csv.
3. Smoke test với fixture phased; lưu `star.csv` golden.

## Lệnh đã chạy

```bash
./init.sh
pixi run check   # 18 passed
```

## Blocker / câu hỏi mở

- 5 câu hỏi trong `AGENTS.md` §8.
- Không có blocker kỹ thuật.
