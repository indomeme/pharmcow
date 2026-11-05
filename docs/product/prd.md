# PRD — PharmCOW

- **Trạng thái:** Draft v0.2 (panel dược chất)
- **Liên quan:** [PLAN](../PLAN.md), [PGx domain](../domain/pgx.md), [VCF input](../domain/vcf-input.md)
- **Một câu:** Ứng dụng web local biến VCF đã imputation thành báo cáo PGx theo **một panel dược chất + gene panel nhỏ**; MVP thử nghiệm với nhóm thuốc trầm cảm.

> Research/educational use only. Không phải thiết bị y tế, không dùng để ra quyết định điều trị.

---

## 1. Vấn đề

Một pipeline PGx hiện có thường gồm nhiều bước rời rạc: kiểm tra VCF, chạy pypgx, parse kết quả, tra CPIC, dựng báo cáo. Người dùng phải biết trước:
- VCF có đúng build, đã phased, đã index chưa;
- panel dược chất nào đang được đánh giá;
- gene nào gọi được, gene nào indeterminate;
- khuyến nghị nào áp dụng cho phenotype nào;
- báo cáo có giới hạn gì.

Mục tiêu của PharmCOW là gom các bước này thành **một luồng tự phục vụ theo panel**, đồng thời hiển thị rõ dữ liệu nào đã dùng, dữ liệu nào thiếu, và kết quả không dùng cho lâm sàng.

## 2. Người dùng và bối cảnh

- **Người dùng chính:** sinh viên/nghiên cứu viên làm đồ án, chạy trên máy cá nhân.
- **Không có multi-user:** một người dùng, không đăng nhập, dữ liệu nằm local.
- **Đầu vào:** VCF đã imputation (minimac4 hoặc tương đương), đã bgzip + index, fully phased, GRCh37/GRCh38.
- **Panel:** một nhóm bệnh/nhóm dược chất + danh sách dược chất + gene panel nhỏ.
- **Đầu ra:** báo cáo HTML/PDF cho panel đã chọn + dữ liệu trung gian để kiểm tra.

### Panel pilot: Antidepressants

| Nhóm | Dược chất | Gene |
|---|---|---|
| SSRI | citalopram, escitalopram, fluvoxamine, paroxetine, sertraline | CYP2D6, CYP2C19 |
| TCA | amitriptyline, clomipramine, desipramine, doxepin, imipramine, nortriptyline, trimipramine | CYP2D6, CYP2C19 |

12 dược chất, 2 gene; nguồn khuyến nghị: pypgx public `recommendation-table` (0.27.0).

## 3. Mục tiêu

1. Chọn panel, upload VCF và nhận báo cáo PGx mà không cần chạy tay từng lệnh.
2. Chặn sớm VCF không hợp lệ với thông báo rõ ràng.
3. Gọi star allele cho **gene trong panel** bằng pypgx 0.27 public.
4. Tra khuyến nghị CPIC public cho **dược chất trong panel**, hiển thị CPIC level + guideline link.
5. Xuất HTML/PDF có cấu trúc, có panel, disclaimer và phần giới hạn.
6. Giữ khả năng chuyển SQLite → Postgres chỉ bằng cấu hình.

### Non-goals (MVP)
- Không chạy toàn bộ 58 gene / toàn bộ 59 dược chất public trong một lần.
- Không chẩn đoán, không đưa ra quyết định điều trị.
- Không HLA, không CNV/SV.
- Không dùng bảng/fork riêng VN; không hứa “khớp bản VN”.
- Không auth, multi-tenant, audit/review workflow.
- Không nhận VCF unphased; không tự phase.
- Không xử lý dữ liệu bệnh nhân thật.

## 4. Use cases

| ID | Use case | Kết quả |
|---|---|---|
| UC-1 | Chọn panel + upload VCF phased + chọn assembly, chạy | Run được tạo, xử lý nền, xem tiến trình |
| UC-2 | Upload VCF unphased/missing/không index | Bị từ chối trước khi gọi pypgx, lỗi rõ ràng |
| UC-3 | Theo dõi run | Thấy panel, stage hiện tại, lỗi nếu có |
| UC-4 | Xem báo cáo | HTML có panel, gene table, drug table, limitations |
| UC-5 | Tải PDF | PDF A4, cùng nội dung với HTML |
| UC-6 | Xem lại run cũ | Danh sách run + report tương ứng |
| UC-7 | Kiểm tra môi trường | `pharmcow selftest` báo pypgx/CPIC/bcftools/WeasyPrint |

## 5. Yêu cầu chức năng

| ID | Yêu cầu | Ưu tiên |
|---|---|---|
| FR-1 | Chọn panel từ catalog (MVP: antidepressants) | Must |
| FR-2 | Upload 1 file VCF (.vcf.gz), tùy chọn kèm .tbi/.csi | Must |
| FR-3 | Kiểm tra định dạng, index, sample count, assembly, phasing, missing | Must |
| FR-4 | Từ chối VCF lỗi với error code + hướng dẫn | Must |
| FR-5 | Chạy pypgx cho **gene của panel**, lưu `star.csv` | Must |
| FR-6 | Map phenotype → CPIC recommendation cho **dược chất của panel** | Must |
| FR-7 | Tạo report data (JSON) và render HTML | Must |
| FR-8 | Render PDF A4 từ cùng template | Must |
| FR-9 | Hiển thị tiến trình run (stage/status) | Must |
| FR-10 | Danh sách run + report đã tạo | Should |
| FR-11 | `pharmcow selftest` + CLI serve | Should |
| FR-12 | SQLite mặc định, Postgres qua `PHARMCOW_DATABASE_URL` | Should |
| FR-13 | Dockerfile chạy local | Should |
| FR-14 | Xóa run + dữ liệu liên quan | Could |
| FR-15 | Filter report theo CPIC level | Could |

## 6. Yêu cầu phi chức năng

- **Local-first:** VCF/PDF không rời máy; không upload lên cloud.
- **Reproducible:** pin pypgx 0.27, `pandas<3`, panel catalog version; ghi version vào report/run.
- **Hiệu năng:** panel trầm cảm (2 gene, 12 dược chất) ≤ 1 phút/mẫu trên máy test; UI phản hồi < 1s.
- **Dung lượng:** VCF/PDF lưu trong `data/`; có thể xóa run.
- **An toàn:** không log genotype; không commit VCF/PDF; không đưa dữ liệu thật vào repo.
- **Khả dụng:** thông báo lỗi bằng ngôn ngữ người dùng, không chỉ stack trace.
- **Khả chuyển:** SQLite cho MVP; Postgres cho sau này, cùng schema.

## 7. Input / Output

### Input
- 1 VCF bgzip + index, fully phased, GRCh37/38, 1–96 sample.
- 1 panel (MVP: `antidepressants`), tùy chọn assembly (`auto`, `GRCh37`, `GRCh38`).

### Output
- Run status + panel + stage + error (nếu có).
- `star.csv`: `index, gene, Genotype, Phenotype` cho gene của panel.
- Report data JSON: panel, sample, assembly, genes, drug recommendations, versions, notes.
- Report HTML/PDF: panel, gene table, drug table nhóm theo CPIC level, limitations, disclaimer.

## 8. Acceptance criteria

- Chọn panel antidepressants + upload VCF hợp lệ → run `done`, có ít nhất 1 report HTML/PDF.
- Report chỉ chứa 12 dược chất thuộc panel; không hiện dược chất ngoài panel.
- Gene ngoài panel không có trong gene table.
- Upload VCF unphased → `failed` với `INPUT_UNPHASED`, không gọi pypgx.
- Upload VCF missing genotype → `failed` với `INPUT_MISSING`.
- Upload VCF không index → tạo index được hoặc báo `INPUT_NO_INDEX`.
- Report có disclaimer “not for clinical use” và phần giới hạn dữ liệu.
- `ruff check`, `ruff format --check`, `pytest` pass.
- Benchmark panel được ghi lại trong docs/evidence.

## 9. Xử lý lỗi (dự kiến)

| Code | Khi nào | Thông báo cho người dùng |
|---|---|---|
| `PANEL_UNKNOWN` | Panel không có trong catalog | “Panel không hợp lệ; chọn lại.” |
| `INPUT_INVALID_VCF` | Không đọc được header/format | “File không phải VCF hợp lệ…” |
| `INPUT_NO_INDEX` | Không có .tbi/.csi và không tạo được | “Cần bgzip + tabix index…” |
| `INPUT_UNPHASED` | GT dùng `/` | “VCF chưa fully phased; phase trước khi upload.” |
| `INPUT_MISSING` | Có GT `./.` | “VCF còn missing genotype; lọc/impute lại.” |
| `ASSEMBLY_UNKNOWN` | Không detect được build | “Chọn GRCh37 hoặc GRCh38.” |
| `INPUT_TOO_MANY_SAMPLES` | > 96 sample | “Tối đa 96 sample/lần.” |
| `INPUT_EMPTY` | VCF không có biến thể | “VCF rỗng hoặc không có variant.” |
| `TOOL_FAILED` | pypgx/WeasyPrint lỗi | “Pipeline lỗi; xem log.” |

## 10. Tiêu chí thành công

- VCF lỗi bị chặn trước khi tốn thời gian gọi gene.
- Report đọc được trong 1 phút, có panel, gene không gọi được và lý do.
- Người dùng không cần biết pypgx CLI hay tự lọc dược chất.
- Có thể chuyển Postgres mà không sửa code nghiệp vụ.

## 11. Ràng buộc & phụ thuộc

- pypgx 0.27.0 public; pandas 2.x (`<3`).
- VCF phải phased; không có Java/Beagle.
- Dữ liệu CPIC public; không phải bảng VN.
- Mỗi panel cần catalog dược chất + gene + version.
- Nếu chạy nhiều instance với Postgres: cần shared storage (S3/volume) cho file.
- Báo cáo chỉ mang tính research/education.

## 12. Câu hỏi mở

- MVP có filter report theo CPIC level không?
- Lưu lịch sử run lâu dài hay xóa sau khi tải PDF?
- UI chỉ 1 sample/lần hay hiển thị nhiều sample trong 1 VCF?
- Có cần phân biệt “not callable” theo lý do (thiếu marker vs indeterminate) không?
- Có cần cho chọn nhiều panel trong một run, hay 1 panel/lần?

## 13. Tham chiếu

- [PLAN](../PLAN.md)
- [PGx domain](../domain/pgx.md)
- [VCF input](../domain/vcf-input.md)
- pypgx: <https://pypgx.readthedocs.io/>
- CPIC: <https://cpicpgx.org/>
- PharmGKB: <https://www.pharmgkb.org/>
