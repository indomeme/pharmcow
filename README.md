# PharmCOW

Personal PGx report generator: phased, imputed VCF → pypgx star alleles →
CPIC recommendations → HTML/PDF report, scoped by a drug/gene panel
(MVP: antidepressants — 12 drugs, CYP2D6/CYP2C19).

> Research/educational use only. Not a medical device and not clinical advice.

## Trạng thái

Đang ở giai đoạn **code**: F003-F010 (app, upload, QC, pypgx panel, CPIC, report, UI, Docker, Postgres) đã xong; F012 (demo rehearsal) là bước tiếp theo.

- Kế hoạch: [`docs/PLAN.md`](docs/PLAN.md)
- PRD: [`docs/product/prd.md`](docs/product/prd.md)
- Domain: [`docs/domain/pgx.md`](docs/domain/pgx.md),
  [`docs/domain/vcf-input.md`](docs/domain/vcf-input.md)
- Panel catalog: [`docs/contracts/panel-catalog.md`](docs/contracts/panel-catalog.md)
- Nguồn tham khảo: [`docs/REFERENCES.md`](docs/REFERENCES.md)
- Làm việc với agent: [`AGENTS.md`](AGENTS.md), [`feature_list.json`](feature_list.json),
  [`progress.md`](progress.md), [`session-handoff.md`](session-handoff.md)

## Docker

```bash
docker build -t pharmcow .
docker volume create pharmcow-data
docker run --rm -p 127.0.0.1:8000:8000 -v pharmcow-data:/app/data pharmcow
```

Mở <http://127.0.0.1:8000>. Image chạy bằng user `appuser`, có healthcheck `/healthz`.

## Môi trường

- Python **3.12.16** (pin trong `pixi.toml`).
- `pixi.lock` đã khóa dependency.
- `pixi run check` = `ruff check` + `ruff format --check` + `pytest`.
- `pixi run serve-prod` = Uvicorn bind `0.0.0.0:8000` (dùng trong Docker).

```bash
pixi install
pixi run check
```

Hoặc dùng wrapper:

```bash
./init.sh
```

Hiện `init.sh` chỉ chạy `pixi install` vì chưa có `src/`/`tests/`; khi F003 xong sẽ chạy `pixi run check`.
