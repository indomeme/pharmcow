# Progress

- **Session:** 11
- **Phase:** code — F010 done, F012 demo preparation
- **Active feature:** `F012`

## Đã xong F010

- `Dockerfile` (pixi 0.81.0 pinned digest, user `appuser`, healthcheck).
- `.dockerignore`, `.env.example`.
- Docker image build OK; `/healthz` 200; upload → PDF A4 2 trang trong container.
- Postgres switch: upload → done → report; bảng `runs/samples/reports`.
- 29 test pass.

## Đang làm — F012

1. Chạy demo 3 lần, chụp màn hình/PDF.
2. Viết evidence: commands, outputs, benchmark, known limits.
3. Chuẩn bị backup offline và Q&A.

## Tiếp theo

- Demo rehearsal; sau đó thesis/report.

## Evidence

- `docker build` OK; container health 200.
- Container run: done; PDF 2 trang A4.
- Postgres run: done; 3 bảng.
- `pixi run check` → 29 passed.
