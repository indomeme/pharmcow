# PharmCOW — Kế hoạch tổng thể

- **Trạng thái:** Bản nháp v0.2 (panel dược chất)
- **Nguồn:** file DATN của bạn (mục 3–4), hiện là `PGNV - Nguyễn Anh Tuấn - 20204930.xlsx`
- **Phạm vi:** đồ án tốt nghiệp 6 tín chỉ, 17 tuần, khoảng 12 giờ/tuần
- **Một câu:** Ứng dụng web chạy local, biến VCF đã imputation và fully-phased thành báo cáo PGx **theo một panel dược chất + gene panel nhỏ**; MVP thử nghiệm với nhóm thuốc trầm cảm.

> Chỉ dùng cho nghiên cứu/học tập. Không phải thiết bị y tế và không dùng để ra quyết định điều trị.

---

## 1. Mục tiêu

Cung cấp một luồng tự phục vụ duy nhất:

```
upload VCF → QC đầu vào → pypgx gọi star allele (gene của panel)
→ khuyến nghị CPIC cho dược chất trong panel → báo cáo HTML/PDF
```

Hệ thống phải hiển thị rõ panel đang dùng, dược chất nào được đánh giá, gene nào không gọi được và giới hạn dữ liệu — thay vì tạo báo cáo “trông hợp lệ” cho mọi thứ.

---

## 2. Phạm vi

### Trong phạm vi (MVP)
- Mỗi lần chạy: 1 VCF, 1–96 mẫu, bgzip + index, **fully phased**, GRCh37 hoặc GRCh38.
- Chọn **một panel** gồm:
  - nhóm bệnh/nhóm dược chất (ví dụ: trầm cảm),
  - danh sách dược chất (active substances),
  - gene panel nhỏ liên quan.
- QC đầu vào: index, assembly, phasing, missing genotype, số mẫu.
- Gọi star allele bằng **pypgx 0.27.0 public** cho **các gene trong panel**, không chạy toàn bộ 58 gene.
- Khuyến nghị CPIC public cho **các dược chất trong panel**.
- Báo cáo HTML + PDF A4: panel, gene table, drug table, CPIC level, limitations.
- Web UI local (FastAPI + htmx), CLI, SQLite mặc định, Postgres tuỳ chọn.
- Test, fixture mẫu, Docker image, runbook.

### Ngoài phạm vi (MVP)
- Chạy toàn bộ 58 gene và toàn bộ 59 dược chất public trong một lần (để post-MVP).
- HLA imputation; CNV/SV; fork/bảng riêng cho VN.
- Validation lâm sàng, chẩn đoán, khuyến nghị điều trị.
- Multi-tenant, authentication, quy trình review/audit.
- Dữ liệu bệnh nhân thật; triển khai production quy mô lớn.

### 2.1 Panel pilot: Antidepressants

| Nhóm dược chất | Dược chất | Gene |
|---|---|---|
| SSRI | citalopram, escitalopram, fluvoxamine, paroxetine, sertraline | CYP2D6, CYP2C19 |
| TCA | amitriptyline, clomipramine, desipramine, doxepin, imipramine, nortriptyline, trimipramine | CYP2D6, CYP2C19 |

- **12 dược chất**, 2 gene; nguồn khuyến nghị: pypgx public `recommendation-table` (0.27.0).
- Báo cáo chỉ hiện 12 dược chất này (và chỉ các dòng khớp phenotype).
- Gene ngoài panel không chạy, không hiện trong report.
- Panel khác (tim mạch, ung thư, giảm đau…) là mở rộng sau khi MVP ổn định.

---

## 3. Mục tiêu → kết quả cụ thể

| Mục tiêu (Excel §3) | Kết quả trong dự án |
|---|---|
| 3.1 Kiến thức | PGx cơ bản (star allele, diplotype, phenotype, activity score, CPIC level), VCF/imputation/phasing, GRCh37/38, pypgx, panel dược chất/gene, giới hạn dữ liệu public. |
| 3.2 Công nghệ | Python 3.12.16 (pinned), FastAPI, Jinja2, htmx, SQLite/SQLAlchemy, pypgx 0.27, pysam, bcftools, WeasyPrint, pixi, pytest, Git, Docker. |
| 3.3 Kỹ năng | Phân tích yêu cầu/scope, thiết kế panel + kiến trúc, ADR, data/API, UI/UX, testing, benchmark, viết tài liệu. |
| 3.4 Sản phẩm | App local: chọn panel → upload → QC → star calling → CPIC → HTML/PDF; CLI, Dockerfile, fixture, test suite, docs, kết quả đánh giá panel trầm cảm. |
| 3.5 Vấn đề thực tế | Thay pipeline thủ công bằng luồng tự phục vụ; giới hạn phạm vi theo panel để dễ kiểm chứng; chặn VCF lỗi sớm; tái sử dụng pypgx/CPIC public; hiển thị gene không gọi được và dược chất không đánh giá được. |

---

## 4. Work packages (17 tuần)

| WP | Tuần | Nội dung chính | Đầu ra / điều kiện hoàn thành |
|---|---|---|---|
| **WP1 — Khảo sát tài liệu** | 1–3 | PGx; CPIC; VCF/imputation/phasing; pypgx; panel dược chất/gene; chốt scope/non-goals | PRD, domain docs; **panel pilot trầm cảm được chốt** |
| **WP2 — Nghiên cứu công nghệ** | 4–5 | FastAPI/htmx; SQLite; pypgx API/CLI; pysam/bcftools; WeasyPrint; pixi/Docker; spike trên 2 gene panel | ADR pypgx public + phased-only; `star.csv` cho 2 gene từ VCF mẫu |
| **WP3 — Phân tích và thiết kế** | 6–7 | Use case; kiến trúc; data model; contract panel/`star.csv`/report; QC; wireframe | Architecture, 3–4 ADR, contracts (gồm `panel-catalog.md`), schema DB |
| **WP4 — Lập trình** | 8–13 | Panel config; QC; pypgx adapter; CPIC mapping; report HTML/PDF; UI htmx; CLI; Docker | End-to-end panel trầm cảm cho 1–2 mẫu; demo tăng dần |
| **WP5 — Kiểm thử và đánh giá** | 14–17 | Unit/E2E; benchmark panel; case lỗi; layout PDF; docs/thesis/demo | `pixi run check` green; benchmark + ảnh chụp; draft thesis + demo |

### Milestones
- **M1 (cuối WP1):** chốt scope + panel pilot.
- **M2 (cuối WP2):** pypgx chạy được 2 gene panel trên VCF phased.
- **M3 (cuối WP3):** chốt kiến trúc, panel catalog, report contract, DB.
- **M4 (giữa WP4):** lần đầu end-to-end panel trầm cảm + PDF.
- **M5 (cuối WP5):** tag v0.1; test, benchmark, thesis, demo.

---

## 5. Sản phẩm bàn giao

| Loại | Hạng mục |
|---|---|
| Docs | PRD, domain notes, panel catalog, kiến trúc + ADR, data contract, testing, runbook, task spec |
| Code | FastAPI app, background job runner, panel config, pypgx adapter, CPIC mapping, report renderer, UI htmx, CLI |
| Chất lượng | Unit/E2E test, fixture mẫu, lint/format (`ruff`), `pixi run check` |
| Vận hành | `Dockerfile`, `.env.example`, tài liệu chuyển SQLite → Postgres |
| Thesis | Báo cáo, kết quả đánh giá panel trầm cảm, kịch bản demo |

---

## 6. Tiêu chí thành công

- VCF không hợp lệ (unphased/missing/không index) bị từ chối kèm thông báo rõ.
- Panel trầm cảm: **12 dược chất, 2 gene**, chạy trong **≤ 1 phút**/mẫu trên máy test.
- Cả 2 gene panel gọi được trên mẫu test; gene indeterminate hiển thị rõ.
- Report chỉ chứa dược chất thuộc panel; không lẫn dược chất ngoài panel.
- `ruff check`, `ruff format --check`, `pytest` pass.
- PDF A4 đọc được (mục tiêu 4–8 trang cho panel nhỏ), không vỡ dòng bảng.
- Chuyển SQLite → Postgres chỉ bằng `PHARMCOW_DATABASE_URL`.

---

## 7. Rủi ro và cách giảm thiểu

| Rủi ro | Cách xử lý |
|---|---|
| Panel/dược chất bị định nghĩa mơ hồ | `panel-catalog.md` + CSV: panel, drug, class, genes, source, version |
| Dữ liệu pypgx/CPIC public khác kỳ vọng VN | Ghi rõ “public data / not clinical”; so sánh trên mẫu test; không hứa “chuẩn VN” |
| pypgx 0.27 lỗi với pandas 3 | Pin `pandas<3`; smoke test |
| Gene panel không đủ marker | QC/coverage; hiển thị `not callable`, không suy phenotype |
| Report dài vì nhiều phenotype bình thường | Chỉ hiện dòng khớp phenotype; nhóm theo CPIC level; filter nếu cần |
| Mở rộng panel quá sớm | MVP chỉ trầm cảm; panel khác cần task/ADR mới |
| Postgres + file local nhiều instance | MVP single-host; ghi rõ cần shared storage khi scale |

---

## 8. Docs cần viết tiếp

**WP1 — đã xong:**
- [x] `docs/product/prd.md`
- [x] `docs/domain/pgx.md`
- [x] `docs/domain/vcf-input.md`

**F002 — đã xong:**
- [x] `docs/contracts/panel-catalog.md`
- [x] `docs/architecture/overview.md` + 4 ADR
- [x] `docs/contracts/star-csv.md`, `report-json.md`, `database.md`
- [x] `docs/engineering/testing.md`, `runbook.md`

**F003 — đã xong:**
- [x] `ruff.toml`, `pytest.ini`
- [x] `src/pharmcow/` scaffold + SQLite models
- [x] `GET /healthz`, `pixi run check` (3 test)

**F004 — đã xong:**
- [x] Panel catalog loader + `POST /runs` upload VCF/index
- [x] QC gate: index/assembly/phasing/missing/sample count
- [x] Error codes + test cho từng case
- [x] `pixi run check` (18 test)

**F005 — đã xong:**
- [x] pypgx adapter chạy 1 gene
- [x] Parse `results.zip` → `star.csv`
- [x] Smoke test pypgx + parser (21 test)

**F006 — đã xong:**
- [x] Chạy panel `CYP2D6` + `CYP2C19`
- [x] Gộp `star.csv`, gene fail → `callable=false`
- [x] Benchmark panel (~3.9s/sample, 23 test)

**F007 — đã xong:**
- [x] Map phenotype → CPIC cho 12 dược chất
- [x] CPIC level + guideline
- [x] Test `recommended`/`not_evaluated`/`no_recommendation` (27 test)

**F008 — đã xong:**
- [x] `report/build.py` → report JSON
- [x] `report/render.py` → HTML/PDF A4
- [x] Report nhóm dược chất theo CPIC level; có disclaimer/limitations
- [x] Test report + PDF (29 test)

**F009 — đã xong:**
- [x] Job runner nối QC → panel → CPIC → report
- [x] API status/report routes
- [x] UI htmx: upload, progress, report viewer
- [x] End-to-end test + UI route test (29 test)

**F010 — đã xong:**
- [x] Dockerfile + `.dockerignore`, image chạy local
- [x] Postgres switch verified (bảng runs/samples/reports)
- [x] Test/lint/docs hardening
- [x] PDF A4 2 trang trong container

**Tiếp theo (F012):**
1. Chạy demo 3 lần, chụp màn hình/PDF.
2. Chuẩn bị backup offline.
3. Viết test report/evidence cho hội đồng.

---

## 9. Definition of done (cấp dự án)

- Scope panel trầm cảm ở §2 được bàn giao; non-goals được tôn trọng.
- End-to-end panel trầm cảm chạy với VCF phased mẫu.
- `pixi run check` green; benchmark và case lỗi được ghi lại.
- README/runbook đủ để người khác chạy local.
- Report ghi rõ panel, dược chất, gene không gọi được và disclaimer nghiên cứu.
