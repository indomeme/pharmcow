# PRD — PharmCOW

- **Trạng thái:** Draft v0.1 (WP1)
- **Liên quan:** [PLAN](../PLAN.md), [PGx domain](../domain/pgx.md), [VCF input](../domain/vcf-input.md)
- **Một câu:** Ứng dụng web local biến VCF đã imputation thành báo cáo pharmacogenomics có thể đọc và tải về.

> Research/educational use only. Không phải thiết bị y tế, không dùng để ra quyết định điều trị.

---

## 1. Vấn đề

Một pipeline PGx hiện có thường gồm nhiều bước rời rạc: kiểm tra VCF, chạy pypgx, parse kết quả, tra CPIC, dựng báo cáo. Người dùng phải biết trước:
- VCF có đúng build, đã phased, đã index chưa;
- gene nào gọi được, gene nào indeterminate;
- khuyến nghị nào áp dụng cho phenotype nào;
- báo cáo có giới hạn gì.

Mục tiêu của PharmCOW là gom các bước này thành **một luồng tự phục vụ**, đồng thời hiển thị rõ dữ liệu nào đã dùng, dữ liệu nào thiếu, và kết quả không dùng cho lâm sàng.

## 2. Người dùng và bối cảnh

- **Người dùng chính:** sinh viên/nghiên cứu viên làm đồ án, chạy trên máy cá nhân.
- **Không có multi-user:** một người dùng, không đăng nhập, dữ liệu nằm local.
- **Đầu vào:** VCF đã imputation (minimac4 hoặc tương đương), đã bgzip + index, fully phased, GRCh37/GRCh38.
- **Đầu ra:** báo cáo HTML/PDF + dữ liệu trung gian để kiểm tra.

## 3. Mục tiêu

1. Upload một VCF và nhận báo cáo PGx mà không cần chạy tay từng lệnh.
2. Chặn sớm VCF không hợp lệ với thông báo rõ ràng.
3. Gọi star allele cho 58 gene bằng pypgx 0.27 public.
4. Tra khuyến nghị CPIC public và hiển thị CPIC level + guideline link.
5. Xuất HTML/PDF có cấu trúc, có disclaimer và phần giới hạn.
6. Giữ khả năng chuyển SQLite → Postgres chỉ bằng cấu hình.

### Non-goals (MVP)
- Không chẩn đoán, không đưa ra quyết định điều trị.
- Không HLA, không CNV/SV.
- Không dùng bảng/fork riêng VN; không hứa “khớp bản VN”.
- Không auth, multi-tenant, audit/review workflow.
- Không nhận VCF unphased; không tự phase.
- Không xử lý dữ liệu bệnh nhân thật.

## 4. Use cases

| ID | Use case | Kết quả |
|---|---|---|
| UC-1 | Upload VCF phased, chọn assembly, chạy | Run được tạo, xử lý nền, xem tiến trình |
| UC-2 | Upload VCF unphased/missing/không index | Bị từ chối trước khi gọi pypgx, lỗi rõ ràng |
| UC-3 | Theo dõi run | Thấy stage hiện tại, lỗi nếu có |
| UC-4 | Xem báo cáo | HTML có gene table + drug table + limitations |
| UC-5 | Tải PDF | PDF A4, cùng nội dung với HTML |
| UC-6 | Xem lại run cũ | Danh sách run + report tương ứng |
| UC-7 | Kiểm tra môi trường | `pharmcow selftest` báo pypgx/CPIC/bcftools/WeasyPrint |

## 5. Yêu cầu chức năng

| ID | Yêu cầu | Ưu tiên |
|---|---|---|
| FR-1 | Upload 1 file VCF (.vcf.gz), tùy chọn kèm .tbi/.csi | Must |
| FR-2 | Kiểm tra định dạng, index, sample count, assembly, phasing, missing | Must |
| FR-3 | Từ chối VCF lỗi với error code + hướng dẫn | Must |
| FR-4 | Chạy pypgx cho 58 gene, lưu `star.csv` | Must |
| FR-5 | Map phenotype → CPIC recommendation + level + guideline | Must |
| FR-6 | Tạo report data (JSON) và render HTML | Must |
| FR-7 | Render PDF A4 từ cùng template | Must |
| FR-8 | Hiển thị tiến trình run (stage/status) | Must |
| FR-9 | Danh sách run + report đã tạo | Should |
| FR-10 | `pharmcow selftest` + CLI serve | Should |
| FR-11 | SQLite mặc định, Postgres qua `PHARMCOW_DATABASE_URL` | Should |
| FR-12 | Dockerfile chạy local | Should |
| FR-13 | Xóa run + dữ liệu liên quan | Could |
| FR-14 | Filter report theo CPIC level | Could |

## 6. Yêu cầu phi chức năng

- **Local-first:** VCF/PDF không rời máy; không upload lên cloud.
- **Reproducible:** pin pypgx 0.27, `pandas<3`, ghi version vào report/run.
- **Hiệu năng:** 58 gene ≤ 2 phút/mẫu trên máy test; UI phản hồi < 1s cho thao tác thường.
- **Dung lượng:** VCF/PDF lưu trong `data/`; có thể xóa run.
- **An toàn:** không log genotype; không commit VCF/PDF; không đưa dữ liệu thật vào repo.
- **Khả dụng:** thông báo lỗi bằng ngôn ngữ người dùng, không chỉ stack trace.
- **Khả chuyển:** SQLite cho MVP; Postgres cho sau này, cùng schema.

## 7. Input / Output

### Input
- 1 VCF bgzip + index, fully phased, GRCh37/38, 1–96 sample.
- Tùy chọn: assembly (`auto`, `GRCh37`, `GRCh38`).

### Output
- Run status + stage + error (nếu có).
- `star.csv`: `index, gene, Genotype, Phenotype` (và cột mở rộng nếu cần).
- Report data JSON: sample, assembly, genes, drug recommendations, versions, notes.
- Report HTML/PDF: gene table, drug table nhóm theo CPIC level, limitations, disclaimer.

## 8. Acceptance criteria

- Upload VCF hợp lệ → run `done`, có ít nhất 1 report HTML và PDF.
- Upload VCF unphased → `failed` với `INPUT_UNPHASED`, không gọi pypgx.
- Upload VCF missing genotype → `failed` với `INPUT_MISSING`.
- Upload VCF không index → tạo index được hoặc báo `INPUT_NO_INDEX`.
- Report có disclaimer “not for clinical use” và phần giới hạn dữ liệu.
- `ruff check`, `ruff format --check`, `pytest` pass.
- 58-gene benchmark được ghi lại trong docs/evidence.

## 9. Xử lý lỗi (dự kiến)

| Code | Khi nào | Thông báo cho người dùng |
|---|---|---|
| `INPUT_INVALID_VCF` | Không đọc được header/format | “File không phải VCF hợp lệ…” |
| `INPUT_NO_INDEX` | Không có .tbi/.csi và không tạo được | “Cần bgzip + tabix index…” |
| `INPUT_UNPHASED` | GT dùng `/` | “VCF chưa fully phased; phase trước khi upload.” |
| `INPUT_MISSING` | Có GT `./.` | “VCF còn missing genotype; lọc/impute lại.” |
| `ASSEMBLY_UNKNOWN` | Không detect được build | “Chọn GRCh37 hoặc GRCh38.” |
| `INPUT_TOO_MANY_SAMPLES` | > 96 sample | “Tối đa 96 sample/lần.” |
| `INPUT_EMPTY` | VCF không có biến thể | “VCF rỗng hoặc không có variant.” |
| `TOOL_FAILED` | pypgx/WeasyPrint lỗi | “Pipeline lỗi; xem log.” |

## 10. Tiêu chí thành công

- VCF lỗi bị chặn trước khi tốn thời gian gọi 58 gene.
- Report đọc được trong 1 phút, có gene nào không gọi được và lý do.
- Người dùng không cần biết pypgx CLI để chạy.
- Có thể chuyển Postgres mà không sửa code nghiệp vụ.

## 11. Ràng buộc & phụ thuộc

- pypgx 0.27.0 public; pandas 2.x (`<3`).
- VCF phải phased; không có Java/Beagle.
- Dữ liệu CPIC public; không phải bảng VN.
- Nếu chạy nhiều instance với Postgres: cần shared storage (S3/volume) cho file.
- Báo cáo chỉ mang tính research/education.

## 12. Câu hỏi mở

- Có cần filter report theo CPIC level ngay MVP không?
- Có cần lưu lịch sử run lâu dài hay xóa sau khi tải PDF?
- Có cần hỗ trợ VCF nhiều sample > 1 trên UI không, hay chỉ 1 sample/lần?
- Có cần hiển thị “gene not callable” theo lý do cụ thể (thiếu marker vs indeterminate) không?

## 13. Tham chiếu

- [PLAN](../PLAN.md)
- [PGx domain](../domain/pgx.md)
- [VCF input](../domain/vcf-input.md)
- pypgx: <https://pypgx.readthedocs.io/>
- CPIC: <https://cpicpgx.org/>
- PharmGKB: <https://www.pharmgkb.org/>
