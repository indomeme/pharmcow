# PharmCOW — Kế hoạch tổng thể

- **Trạng thái:** Bản nháp v0.1
- **Nguồn:** file DATN của bạn (mục 3–4), hiện là `PGNV - Nguyễn Anh Tuấn - 20204930.xlsx`
- **Phạm vi:** đồ án tốt nghiệp 6 tín chỉ, 17 tuần, khoảng 12 giờ/tuần
- **Một câu:** Ứng dụng web chạy local, biến VCF đã imputation và fully-phased thành báo cáo pharmacogenomics (star allele → khuyến nghị CPIC → HTML/PDF).

> Chỉ dùng cho nghiên cứu/học tập. Không phải thiết bị y tế và không dùng để ra quyết định điều trị.

---

## 1. Mục tiêu

Cung cấp một luồng tự phục vụ duy nhất:

```
upload VCF → QC đầu vào → pypgx gọi star allele → khuyến nghị CPIC → báo cáo HTML/PDF
```

Hệ thống phải hiển thị rõ yêu cầu đầu vào, kết quả trung gian và giới hạn của dữ liệu, thay vì âm thầm tạo ra một báo cáo trông có vẻ hợp lệ.

---

## 2. Phạm vi

### Trong phạm vi
- Mỗi lần chạy: 1 VCF, 1–96 mẫu, bgzip + index, **fully phased**, GRCh37 hoặc GRCh38.
- QC đầu vào: index, assembly, phasing, missing genotype, số mẫu.
- Gọi star allele bằng **pypgx 0.27.0 public** cho 58 gene của sản phẩm.
- Khuyến nghị CPIC từ bảng public `recommendation` / `cpic` đi kèm pypgx.
- Báo cáo HTML + PDF A4: bảng gene, khuyến nghị thuốc, CPIC level, giới hạn.
- Web UI local (FastAPI + htmx), CLI, SQLite mặc định, Postgres tuỳ chọn.
- Test, fixture mẫu, Docker image, runbook.

### Ngoài phạm vi (MVP)
- HLA imputation; CNV/SV; fork/bảng riêng cho VN.
- Validation lâm sàng, chẩn đoán, khuyến nghị điều trị.
- Multi-tenant, authentication, quy trình review/audit.
- Dữ liệu bệnh nhân thật; triển khai production quy mô lớn.

---

## 3. Mục tiêu → kết quả cụ thể

| Mục tiêu (Excel §3) | Kết quả trong dự án |
|---|---|
| 3.1 Kiến thức | Nắm PGx cơ bản (star allele, diplotype, phenotype, activity score, CPIC level), VCF/imputation/phasing, GRCh37/38, pypgx và dữ liệu CPIC public, kiến trúc web/report, giới hạn của dữ liệu public. |
| 3.2 Công nghệ | Python 3.12, FastAPI, Jinja2, htmx, SQLite/SQLAlchemy, pypgx 0.27, pysam, bcftools, WeasyPrint, uv, pytest, Git, Docker. |
| 3.3 Kỹ năng | Phân tích yêu cầu/scope, thiết kế kiến trúc và ADR, thiết kế data/API, UI/UX, testing, benchmark, debug, viết tài liệu kỹ thuật. |
| 3.4 Sản phẩm | App local hoàn chỉnh (upload → QC → star calling → CPIC → HTML/PDF), CLI, Dockerfile, fixture mẫu, test suite, docs, kết quả đánh giá. |
| 3.5 Vấn đề thực tế | Thay pipeline thủ công/phân mảnh bằng luồng tự phục vụ; chặn VCF không hợp lệ trước khi tính toán; tái sử dụng pypgx/CPIC public thay vì tự xây DB; tạo báo cáo tái lập được; hiển thị gene indeterminate và các phân tích ngoài phạm vi. |

---

## 4. Work packages (17 tuần)

| WP | Tuần | Nội dung chính | Đầu ra / điều kiện hoàn thành |
|---|---|---|---|
| **WP1 — Khảo sát tài liệu** | 1–3 | Kiến thức PGx; CPIC; VCF/imputation/phasing; pypgx; các công cụ PGx hiện có; chốt scope và non-goals | `docs/product/prd.md`, `docs/domain/pgx.md`, `docs/domain/vcf-input.md`; scope được chốt |
| **WP2 — Nghiên cứu công nghệ** | 4–5 | FastAPI/htmx; SQLite; pypgx API/CLI; pysam/bcftools; WeasyPrint; uv/Docker; spike trên VCF thật | ADR cho pypgx public + phased-only; tạo được `star.csv` cho 1 gene từ VCF mẫu |
| **WP3 — Phân tích và thiết kế** | 6–7 | Use case; kiến trúc; data model; contract `star.csv`/report; quy tắc QC; wireframe UI; rủi ro | `docs/architecture/overview.md`, 3–4 ADR, `docs/contracts/*`, schema DB; thiết kế được review |
| **WP4 — Lập trình** | 8–13 | QC; adapter/parser pypgx; mapping CPIC; report data + HTML/PDF; UI htmx; CLI; Docker | Chạy end-to-end 1–2 mẫu có report; demo tăng dần |
| **WP5 — Kiểm thử và đánh giá** | 14–17 | Unit + E2E; benchmark 58 gene; case đầu vào lỗi; layout PDF; docs/thesis/demo | `make check` green; benchmark + ảnh chụp; draft thesis + demo |

### Milestones
- **M1 (cuối WP1):** chốt scope và docs domain.
- **M2 (cuối WP2):** spike pypgx chạy trên VCF phased mẫu.
- **M3 (cuối WP3):** chốt kiến trúc, contract, thiết kế DB.
- **M4 (giữa WP4):** lần đầu chạy end-to-end và có PDF.
- **M5 (cuối WP5):** tag v0.1; test, benchmark, thesis, demo.

---

## 5. Sản phẩm bàn giao

| Loại | Hạng mục |
|---|---|
| Docs | PRD, domain notes, kiến trúc + ADR, data contract, testing, runbook, task spec |
| Code | FastAPI app, background job runner, pypgx adapter, CPIC mapping, report renderer, UI htmx, CLI |
| Chất lượng | Unit/E2E test, fixture mẫu, lint/format (`ruff`), `make check` |
| Vận hành | `Dockerfile`, `.env.example`, tài liệu chuyển SQLite → Postgres |
| Thesis | Báo cáo, kết quả đánh giá, kịch bản demo |

---

## 6. Tiêu chí thành công

- VCF không hợp lệ (unphased / missing / không có index) bị từ chối kèm thông báo rõ ràng.
- Chạy 58 gene trên 1 mẫu test hoàn tất trong **≤ 2 phút**; baseline từ bản prototype trước là ~40 giây.
- ≥ 50/58 gene gọi được trên mẫu test (prototype trước: 52/58).
- `ruff check`, `ruff format --check`, `pytest` đều pass.
- PDF A4 đọc được (mục tiêu 8–12 trang), không có dòng bảng bị vỡ.
- Chuyển SQLite → Postgres chỉ cần `PHARMCOW_DATABASE_URL` + cài extra.

---

## 7. Rủi ro và cách giảm thiểu

| Rủi ro | Cách xử lý |
|---|---|
| Dữ liệu pypgx/CPIC public khác kỳ vọng VN | Ghi rõ “public data / not clinical”; ghi version; so sánh trên mẫu test trước khi nói “chính xác” |
| pypgx 0.27 lỗi với pandas 3 | Pin `pandas<3`; smoke test trong `init.sh`/CI |
| VCF đa dạng (assembly, phasing, missing, multiallelic) | QC gate + fixture cho từng case lỗi |
| Report dài vì nhiều phenotype bình thường | Nhóm theo CPIC level; filter tuỳ chọn; giữ layout in ấn |
| Postgres + file local khi chạy nhiều instance | MVP single-host; ghi rõ cần S3/shared volume nếu scale |
| Scope creep (HLA/CNV/auth) | Non-goals rõ; muốn thêm phải có ADR mới |

---

## 8. Docs cần viết tiếp

**WP1 — đã xong:**
- [x] `docs/product/prd.md` — user story, scope, non-goals.
- [x] `docs/domain/pgx.md` — star allele, phenotype, CPIC, giới hạn.
- [x] `docs/domain/vcf-input.md` — quy tắc phased/indexed/GRCh37-38.

**Tiếp theo:**
1. `docs/architecture/overview.md` + 3–4 ADR ngắn.
2. `docs/contracts/star-csv.md`, `report-json.md`, `database.md`.
3. `docs/engineering/testing.md`, `runbook.md`.
4. `docs/tasks/0001-scaffold.md` — task triển khai đầu tiên.
5. `AGENTS.md` + `feature_list.json` + `progress.md` — sau khi docs ổn định.

---

## 9. Definition of done (cấp dự án)

- Scope ở §2 được bàn giao; non-goals được tôn trọng.
- Luồng end-to-end chạy được với VCF phased mẫu.
- `make check` green; benchmark và các case lỗi được ghi lại.
- README/runbook đủ để người khác chạy local.
- Báo cáo ghi rõ mục đích nghiên cứu và giới hạn dữ liệu.
