# AGENTS.md — PharmCOW

Hướng dẫn làm việc cho coding agent. Đọc file này trước, sau đó đọc đúng docs được liệt kê.

## 0. Trạng thái hiện tại

- **Giai đoạn:** code (F008 đã xong, F009 bắt đầu).
- **Active feature:** `F009` — UI htmx: upload, progress, report viewer (xem `feature_list.json`).
- **MVP theo panel:** pilot `antidepressants` — 12 dược chất, gene `CYP2D6` + `CYP2C19`.
- **Đã có:** FastAPI + SQLite + `/healthz`, upload + QC, pypgx panel runner, CPIC mapping, report HTML/PDF (29 test). Chưa có UI/job runner. Python 3.12.16 trong pixi.
- **Không commit** file Excel/DATN, VCF, PDF, `data/`.

## 1. Đọc gì trước

Theo thứ tự:

1. `docs/PLAN.md` — scope, 5 work package, milestone, non-goals.
2. `docs/product/prd.md` — yêu cầu, use case, acceptance, error codes.
3. `docs/domain/pgx.md` — star allele, phenotype, CPIC, pypgx, giới hạn.
4. `docs/domain/vcf-input.md` — điều kiện VCF đầu vào, QC gate.
5. `docs/architecture/overview.md` + `docs/architecture/adr/` — kiến trúc và quyết định.
6. `docs/contracts/` — panel catalog, star CSV, report JSON, database.
7. `feature_list.json` + `progress.md` — đang làm gì.
8. `session-handoff.md` — bàn giao phiên trước (nếu có).

Không cần đọc toàn bộ repo trước khi bắt đầu; đọc đúng feature đang active.

## 2. Nguyên tắc bất biến (không tự ý thay đổi)

- MVP chạy theo **panel** (pilot: antidepressants, 12 dược chất, 2 gene); không chạy toàn bộ 58 gene mặc định.
- Chỉ nhận **VCF bgzip + index, fully phased, không missing**, GRCh37/GRCh38.
- Star calling dùng **pypgx 0.27.0 public**; không chuyển sang fork VN nếu chưa có ADR mới.
- Pin `pandas<3` (pypgx 0.27 lỗi với pandas 3) và Python `3.12.16` trong `pixi.toml`; không đổi nếu chưa chạy lại toàn bộ test.
- **Không** thêm HLA, CNV/SV, auth/multi-tenant trong MVP; muốn thêm phải có ADR.
- **Không dùng cho lâm sàng.** Mọi report/UI phải có disclaimer research/education.
- Không dùng dữ liệu bệnh nhân thật; không commit VCF/PDF/Excel/DATN.
- Không đổi các contract `star.csv`, report JSON, error code mà không cập nhật docs + tests.
- Không thêm dependency lớn (Java, Beagle, panel 1KGP, DB mới) nếu chưa thảo luận.
- Không force-push, không xóa dữ liệu, không đổi remote nếu chưa được yêu cầu.

## 3. Lệnh

Hiện tại:

```bash
./init.sh        # docs + pixi install + pixi run check
```

Các lệnh thường dùng:

```bash
pixi install
pixi run serve
pixi run test
pixi run lint
pixi run check   # lint + format check + pytest (bắt buộc trước khi báo done)
```

Task `check` đã có trong `pixi.toml`; `pixi run check` đã chạy được (29 test); giữ xanh khi thêm code. Không tự bịa lệnh mới; nếu thiếu task, cập nhật `pixi.toml` + `AGENTS.md`.

## 3.1 Skills đã cài

Project-level trong `.agents/skills/` (khóa bởi `skills-lock.json`):

- `fastapi` — pattern FastAPI/Pydantic. **Bỏ qua** phần khuyên dùng uv, FastAPI Cloud, SQLModel; dự án dùng pixi và local.
- `htmx` — pattern UI htmx/Jinja2.
- `pytest-coverage` — coverage; **không** đặt mục tiêu 100%, chỉ dùng để tìm phần thiếu quan trọng. `pytest-cov` đã có trong pixi.

`docker-development`, `harness-creator`, `git-commit` là skill có sẵn, không nằm trong repo.

## 4. Cấu trúc repo (hiện tại)

```
AGENTS.md
CLAUDE.md
feature_list.json
progress.md
session-handoff.md
init.sh
pixi.toml
pixi.lock
skills-lock.json
.agents/skills/        # fastapi, htmx, pytest-coverage
.claude/skills/        # symlink tới .agents/skills
docs/
  PLAN.md
  product/prd.md
  domain/pgx.md
  domain/vcf-input.md
  contracts/
    panel-catalog.md
    star-csv.md
    report-json.md
    database.md
  architecture/
    overview.md
    adr/0001..0004.md
  engineering/
    testing.md
    runbook.md
  tasks/               # F004+
src/pharmcow/          # F003-F008 done
tests/                 # F003-F008 done
data/                  # local only, gitignored
```

## 5. Workflow cho mỗi task

1. Đọc `progress.md` + feature active trong `feature_list.json`.
2. Nếu feature cần docs/contract chưa có, viết docs trước (đúng thứ tự WP).
3. Chỉ implement feature đang active; việc ngoài scope ghi vào `progress.md`, không làm.
4. Viết/cập nhật test cho cả happy path và failure path.
5. Chạy `./init.sh` (hoặc `pixi run check` khi có) — phải xanh.
6. Ghi evidence vào `progress.md`: lệnh đã chạy + kết quả.
7. Cập nhật `feature_list.json` status, `progress.md`, `session-handoff.md`.
8. **Xin phép commit:** tóm tắt file thay đổi + đề xuất conventional message; chờ người dùng đồng ý rõ ràng. Không tự commit/amend/push.

## 6. Definition of done

Một feature chỉ được coi là xong khi:

- Acceptance criteria trong `feature_list.json` đạt.
- Có test cho case lỗi quan trọng (unphased, missing, indeterminate…).
- `./init.sh` / `pixi run check` pass.
- Docs/contracts cập nhật nếu interface thay đổi.
- `progress.md` có evidence; `session-handoff.md` có bước tiếp theo.
- Không có file dữ liệu/secret bị commit; chỉ commit sau khi được duyệt.

## 7. Guardrails khi dùng tool

- **Tuyệt đối không tự ý commit, amend, rebase, push hoặc tạo tag.** Trước mỗi commit phải hỏi và chỉ thực hiện sau khi người dùng đồng ý rõ ràng; nếu chưa rõ thì hỏi lại.

- Không sửa `docs/PLAN.md`/PRD để hợp thức hóa code sai; nếu scope đổi, ghi rõ lý do + ADR.
- Không chạy lệnh xóa/format toàn repo khi chưa xác nhận.
- Không cài dependency mới mà không ghi lý do vào `progress.md`.
- Không commit `.xlsx`, `data/`, `.venv`, cache.
- Nếu bị chặn bởi môi trường (ví dụ thiếu `pixi`), ghi lại và dùng đường thay thế đã thống nhất, không tự ý đổi toolchain.

## 8. Câu hỏi mở (chờ chốt)

1. MVP có filter report theo CPIC level không?
2. Lưu lịch sử run lâu dài hay xóa sau khi tải PDF?
3. UI chỉ 1 sample/lần hay hiển thị nhiều sample trong 1 VCF?
4. Có cần phân biệt lý do “not callable” (thiếu marker vs indeterminate) không?
5. Một run chỉ 1 panel hay cho chọn nhiều panel?

Nếu câu trả lời ảnh hưởng contract/UI, ghi vào `progress.md` trước khi code.

## 9. Bàn giao cuối phiên

Cập nhật `session-handoff.md`:

- Đang ở feature nào, đã xong gì.
- File đã thêm/sửa.
- Lệnh đã chạy + kết quả.
- Việc tiếp theo (1–3 bước cụ thể).
- Blocker/câu hỏi mở.

Mục tiêu: phiên sau đọc `AGENTS.md` + `progress.md` + `session-handoff.md` là làm tiếp được ngay, không cần chat history.
