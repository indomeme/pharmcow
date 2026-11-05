# Progress

- **Session:** 01
- **Phase:** docs — WP1 hoàn thành, đang ở WP2/WP3 docs
- **Active feature:** `F002` (xem `feature_list.json`)

## Đang làm

`F002` — architecture overview, ADRs, data contracts, testing/runbook.

## Đã xong

- `docs/PLAN.md`: scope, 5 WP, milestone, metrics, rủi ro.
- `docs/product/prd.md`: use case, FR/NFR, acceptance, error codes, non-goals.
- `docs/domain/pgx.md`: star allele, phenotype, CPIC, pypgx, 58 gene, giới hạn.
- `docs/domain/vcf-input.md`: điều kiện VCF, QC gate, lỗi, lệnh kiểm tra.
- `AGENTS.md`, `feature_list.json`, `progress.md`, `session-handoff.md`, `init.sh`.
- `.gitignore`, `.editorconfig`, `CLAUDE.md`, `README.md`.

## Tiếp theo (theo thứ tự)

1. `docs/architecture/overview.md` — luồng upload → QC → pypgx → CPIC → report, component boundaries.
2. `docs/architecture/adr/0001..0004.md` — public pypgx/phased-only; process/job model; storage (SQLite → Postgres); report contract.
3. `docs/contracts/star-csv.md`, `report-json.md`, `database.md`.
4. `docs/engineering/testing.md`, `runbook.md`.
5. Chuyển `F002` sang `done`, mở `F003` (scaffold FastAPI + SQLite + `/healthz`).

## Evidence

- Docs đã viết trong `docs/`; xem `git status`.
- `./init.sh` kiểm tra docs (chưa có code nên chỉ chạy nhánh docs).
- Chưa có benchmark/code vì `F003` chưa bắt đầu.

## Blockers / câu hỏi mở

1. MVP có filter report theo CPIC level không?
2. Lưu lịch sử run lâu dài hay xóa sau khi tải PDF?
3. UI chỉ 1 sample/lần hay hiển thị nhiều sample trong 1 VCF?
4. Có cần phân biệt lý do “not callable” (thiếu marker vs indeterminate) không?

## Ghi chú môi trường

- `uv` dạng snap trong môi trường hiện tại có thể lỗi DBus; nếu vậy dùng binary standalone hoặc đặt `UV=/path/to/uv` khi chạy `init.sh`.
- File Excel/DATN không được commit; `.gitignore` đã chặn `*.xlsx`.
