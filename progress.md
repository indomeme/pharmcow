# Progress

- **Session:** 12
- **Phase:** code — F010 done, F012 demo preparation
- **Active feature:** `F012`

## Đã xong F010

- `Dockerfile` (pixi 0.81.0 pinned digest, user `appuser`, healthcheck).
- `.dockerignore`, `.env.example`.
- Docker image build OK; `/healthz` 200; upload → PDF A4 2 trang trong container.
- Postgres switch: upload → done → report; bảng `runs/samples/reports`.
- 29 test pass.

## Bug fix

- Minimac4 VCF chỉ có `##contig` không length + `##reference=NCBI38` bị báo `ASSEMBLY_UNKNOWN`.
- `qc.py` giờ đọc raw header `##reference`/`##contig length`; detect GRCh38/GRCh37.
- Thêm test `NCBI38` → GRCh38; 30 test pass.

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
- `pixi run check` → 30 passed.
