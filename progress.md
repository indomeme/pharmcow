# Progress

- **Session:** 08
- **Phase:** code — F007 done, F008 bắt đầu
- **Active feature:** `F008`

## Đã xong F007

- `src/pharmcow/recommend/engine.py`: map phenotype → CPIC.
- Chỉ 12 dược chất panel; CPIC level + guideline + PMID.
- 3 trạng thái: `recommended`, `not_evaluated`, `no_recommendation`.
- Không tự tạo recommendation khi bảng trả `None`.
- 27 test pass.

## Đang làm — F008

1. `report/build.py`: gom panel + sample + genes + drugs thành report JSON.
2. `report/render.py`: HTML + PDF A4.
3. Template có disclaimer/limitations.
4. Test build/render.

## Tiếp theo

- F008 done → F009 UI htmx.

## Evidence

- `pixi run check` → **27 passed**.
- 12/12 dược chất được đánh giá với phenotype bình thường.
- `fluvoxamine` + CYP2D6 Ultrarapid → `no_recommendation`.
- Thiếu/Indeterminate gene → `not_evaluated`.
