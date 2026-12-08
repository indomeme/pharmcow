# Progress

- **Session:** 05
- **Phase:** code — F004 done, F005 bắt đầu
- **Active feature:** `F005`

## Đã xong F004

- `src/pharmcow/catalogs/panels.csv` + loader 12 dược chất.
- `POST /runs`: upload `.vcf.gz` + index optional, tạo Run/Sample.
- QC gate (`src/pharmcow/star/qc.py`):
  - BGZF/index
  - GRCh37/GRCh38
  - fully phased
  - missing genotype
  - sample count / empty VCF
- Error codes: `INPUT_*`, `ASSEMBLY_UNKNOWN`, `PANEL_UNKNOWN`.
- Tests: panel loader, QC cases, API upload/index/error.

## Đang làm — F005

1. pypgx adapter chạy 1 gene.
2. Parse `results.zip` → `star.csv`.
3. Smoke test với fixture phased.

## Tiếp theo

- F005 done → F006 chạy panel 2 gene.

## Evidence

- `pixi run check` → **18 passed**.
- Valid upload → `202`, Run `queued`, sample `S1`.
- Unphased/missing/no-index/unknown assembly → 400 với code tương ứng.
- Panel unknown → 422 `PANEL_UNKNOWN`.
