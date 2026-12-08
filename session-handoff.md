# Session handoff — 08

## Trạng thái

- F007 **done**; F008 **in progress**.
- Đã có pypgx panel + CPIC; chưa report.
- Env: Python 3.12.16, pypgx 0.27.0.

## Đã hoàn thành

- `recommend/engine.py`, `DrugRecommendation`.
- CPIC mapping 12 dược chất; 27 test.

## Việc tiếp theo

1. `report/build.py` → report JSON.
2. `report/render.py` → HTML/PDF.
3. Test report + PDF.

## Lệnh đã chạy

```bash
./init.sh
pixi run check   # 27 passed
```

## Blocker / câu hỏi mở

- 5 câu hỏi trong `AGENTS.md` §8.
- Không có blocker kỹ thuật.
