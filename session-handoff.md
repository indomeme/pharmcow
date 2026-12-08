# Session handoff — 10

## Trạng thái

- F009 **done**; F010 **in progress**.
- App chạy end-to-end từ UI.
- Env: Python 3.12.16, pypgx 0.27.0.

## Đã hoàn thành

- Job runner + reset stale runs.
- API status/report HTML/PDF.
- UI htmx upload/status/report.
- 29 test pass.

## Việc tiếp theo

1. Dockerfile + `.dockerignore`.
2. Postgres switch verification.
3. README/runbook/Demo rehearsal.

## Lệnh đã chạy

```bash
./init.sh
pixi run check   # 29 passed
```

## Blocker / câu hỏi mở

- 5 câu hỏi trong `AGENTS.md` §8.
- Không có blocker kỹ thuật.
