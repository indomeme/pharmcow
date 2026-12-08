# Session handoff — 06

## Trạng thái

- F005 **done**; F006 **in progress**.
- Đã có pypgx adapter/parser 1 gene; chưa chạy panel 2 gene.
- Env: Python 3.12.16, pypgx 0.27.0.

## Đã hoàn thành

- `pypgx_runner.py`, `parse.py`, `schemas.py`.
- Contract `star-csv.md` clarified.
- 21 test pass, gồm pypgx smoke CYP4F2.

## Việc tiếp theo

1. `run_panel(panel, vcf, run_dir)` cho `CYP2D6` + `CYP2C19`.
2. Gộp `star.csv`; gene fail → `callable=false`.
3. Benchmark panel; test.

## Lệnh đã chạy

```bash
./init.sh
pixi run check   # 21 passed
```

## Blocker / câu hỏi mở

- 5 câu hỏi trong `AGENTS.md` §8.
- Không có blocker kỹ thuật.
