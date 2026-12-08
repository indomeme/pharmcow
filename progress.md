# Progress

- **Session:** 02
- **Phase:** docs + env — WP1 xong; pixi env đã cài (Python 3.12.16)
- **Active feature:** `F002` (xem `feature_list.json`)

## Quyết định mới

MVP chạy theo **panel** thay vì toàn bộ 58 gene:

- Panel pilot: `antidepressants`.
- 12 dược chất: 5 SSRI + 7 TCA.
- Gene: `CYP2D6`, `CYP2C19`.
- Nguồn: pypgx 0.27.0 public `recommendation-table`.
- Report chỉ hiện dược chất trong panel; gene ngoài panel không chạy.

## Đang làm

`F002` — architecture overview, ADRs, các contract còn lại, testing/runbook.

## Đã xong

- `docs/architecture/overview.md`: cấu trúc codebase MVP, module boundaries, API, DB schema.

- `docs/PLAN.md` v0.2: scope panel, WP, milestone, metrics, risks.
- `docs/product/prd.md` v0.2: panel selection, FR, acceptance, error codes.
- `docs/domain/pgx.md`: thêm §5.1 Panel dược chất.
- `docs/domain/vcf-input.md`: ghi chú coverage theo gene panel.
- `docs/contracts/panel-catalog.md`: schema CSV + 12 dòng pilot.
- `feature_list.json`, `AGENTS.md`, `README.md`, `docs/README.md` cập nhật theo panel.
- Harness: `AGENTS.md`, `CLAUDE.md`, `init.sh`, `progress.md`, `session-handoff.md`.
- `pixi.toml` + `pixi.lock`: Python 3.12.16, pypgx 0.27.0, pandas 2.3.3, pysam, bcftools, FastAPI, WeasyPrint, Ruff, pytest, pytest-cov.
- Project skills: `fastapi`, `htmx`, `pytest-coverage` trong `.agents/skills/` + `skills-lock.json`.

## Tiếp theo

1. `docs/architecture/adr/0001..0004.md` — public pypgx/phased-only, process model, storage, report.
2. `docs/contracts/star-csv.md`, `report-json.md`, `database.md`.
3. `docs/engineering/testing.md`, `runbook.md`.
4. Chuyển `F002` → `done`; mở `F003`.

## Evidence

- `./init.sh` → docs ok; `pixi env ready`; code scaffold chưa có.
- `pixi run python --version` → 3.12.16; pypgx tables 724/518; pandas 2.3.3.
- Panel catalog có 12 dòng; gene union = `CYP2D6`, `CYP2C19`.
- Chưa có benchmark code vì F003 chưa bắt đầu.

## Blockers / câu hỏi mở

1. Filter report theo CPIC level trong MVP?
2. Lưu lịch sử run hay xóa sau khi tải PDF?
3. UI 1 sample hay nhiều sample/lần?
4. Phân biệt lý do `not callable`?
5. Một run 1 panel hay nhiều panel?
