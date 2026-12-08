# Progress

- **Session:** 06
- **Phase:** code — F005 done, F006 bắt đầu
- **Active feature:** `F006`

## Đã xong F005

- `src/pharmcow/star/pypgx_runner.py`: chạy `pypgx run-chip-pipeline` 1 gene.
- `src/pharmcow/star/parse.py`: `results.zip` → `StarCall` + `star.csv`.
- `src/pharmcow/schemas.py`: `StarCall`.
- Test: parser unit + pypgx smoke (CYP4F2).
- Cập nhật contract `star-csv.md`: `callable=true` khi có diplotype; phenotype có thể `Indeterminate`.

## Đang làm — F006

1. Chạy panel `CYP2D6` + `CYP2C19`.
2. Gộp `star.csv` nhiều gene.
3. Gene fail/không callable → row `callable=false`.
4. Benchmark panel; test.

## Tiếp theo

- F006 done → F007 CPIC mapping 12 dược chất.

## Evidence

- `pixi run check` → **21 passed**.
- pypgx CYP4F2 smoke: `results.zip` + `star.csv` parse được.
- `star.csv` contract: 5 cột; `callable` bool.
