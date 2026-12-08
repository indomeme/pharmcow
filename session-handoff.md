# Session handoff — 11

## Trạng thái

- F010 **done**; F012 **in progress**.
- App end-to-end, Docker, Postgres đã chạy.
- Env: Python 3.12.16, pypgx 0.27.0.
- Assembly fix: parse raw `##reference` (`NCBI38`, `hg38`) when pysam returns None; 30 test pass.

## Đã hoàn thành

- Dockerfile + dockerignore + env example.
- Docker image and Postgres verification.
- 29 test pass.

## Việc tiếp theo

1. Demo rehearsal 3 lần.
2. Screenshots/PDF/backup.
3. Evidence + Q&A.

## Lệnh đã chạy

```bash
./init.sh
pixi run check
docker build -t pharmcow:dev .
# container /healthz 200; upload -> PDF 2 trang
# Postgres upload -> done; bảng runs/samples/reports
```

## Blocker / câu hỏi mở

- 5 câu hỏi trong `AGENTS.md` §8.
- Không có blocker kỹ thuật.
