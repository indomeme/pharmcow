# Progress

- **Session:** 07
- **Phase:** code — F006 done, F007 bắt đầu
- **Active feature:** `F007`

## Đã xong F006

- `src/pharmcow/star/panel_runner.py`: chạy tất cả gene panel, gộp `star.csv`.
- Gene fail/không callable → row `callable=false`, `Indeterminate`.
- Test unit (mock fail) + integration pypgx 2 gene.
- Benchmark synthetic: **3.93s/sample**, 2 gene; không lỗi.
- 23 test pass.

## Đang làm — F007

1. Map phenotype → CPIC recommendation.
2. Lọc đúng 12 dược chất panel.
3. CPIC level + guideline.
4. Test `recommended`, `not_evaluated`, `no_recommendation`.

## Tiếp theo

- F007 done → F008 report JSON/HTML/PDF.

## Evidence

- `pixi run check` → **23 passed**.
- `run_panel` thật: CYP2C19 `*38/*38`, CYP2D6 `*1/*1`, 3.93s.
- `star.csv` 2 dòng cho 1 sample.
