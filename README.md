# PharmCOW

Personal PGx report generator: phased, imputed VCF → pypgx star alleles →
CPIC recommendations → HTML/PDF report, scoped by a drug/gene panel
(MVP: antidepressants — 12 drugs, CYP2D6/CYP2C19).

> Research/educational use only. Not a medical device and not clinical advice.

## Trạng thái

Đang ở giai đoạn **docs** (WP1 xong). Chưa có code.

- Kế hoạch: [`docs/PLAN.md`](docs/PLAN.md)
- PRD: [`docs/product/prd.md`](docs/product/prd.md)
- Domain: [`docs/domain/pgx.md`](docs/domain/pgx.md),
  [`docs/domain/vcf-input.md`](docs/domain/vcf-input.md)
- Panel catalog: [`docs/contracts/panel-catalog.md`](docs/contracts/panel-catalog.md)
- Nguồn tham khảo: [`docs/REFERENCES.md`](docs/REFERENCES.md)
- Làm việc với agent: [`AGENTS.md`](AGENTS.md), [`feature_list.json`](feature_list.json),
  [`progress.md`](progress.md), [`session-handoff.md`](session-handoff.md)

## Kiểm tra nhanh

```bash
./init.sh
```

Khi có code (sau F003), `init.sh` sẽ chạy `pixi install` và task `pixi run check` (`ruff` + `pytest`).
