# PGx domain notes

- **Trạng thái:** Draft v0.1 (WP1)
- **Liên quan:** [PRD](../product/prd.md), [VCF input](vcf-input.md), [PLAN](../PLAN.md)

Tài liệu này đủ để hiểu domain và tránh suy diễn sai khi đọc code/report. Không thay thế tài liệu chuyên môn.

---

## 1. Pharmacogenomics (PGx) là gì?

PGx nghiên cứu ảnh hưởng của di truyền đến đáp ứng thuốc. Với một gene, người ta xác định **star allele** (haplotype được đặt tên), ghép thành **diplotype**, suy ra **phenotype** (ví dụ Poor Metabolizer), rồi tra **khuyến nghị CPIC** cho thuốc tương ứng.

Pipeline của PharmCOW:

```
VCF (phased) → star allele → diplotype → phenotype → CPIC recommendation → report
```

## 2. Star allele, haplotype, diplotype

- **Star allele**: tên của một haplotype theo quy ước (ví dụ `CYP2C19*2`). `*1` thường là allele tham chiếu, nhưng không phải lúc nào cũng “hoàn toàn bình thường”.
- **Haplotype**: một chuỗi biến thể trên một nhiễm sắc thể.
- **Diplotype**: cặp allele của một gene, ví dụ `*2/*3` hoặc `*1/*1`.
- **Genotype** trong pypgx là diplotype dạng chuỗi, ví dụ `*2/*3`.

Một gene có thể có nhiều allele với chức năng khác nhau: normal, decreased, no function, increased function, uncertain.

## 3. Phenotype và activity score

- **Phenotype** là nhãn kiểu hình, thường gặp:
  - Poor Metabolizer (PM)
  - Intermediate Metabolizer (IM)
  - Normal Metabolizer (NM)
  - Rapid Metabolizer (RM)
  - Ultrarapid Metabolizer (UM)
  - Với gene không phải enzyme: `Normal Function`, `Decreased Function`, `Indeterminate`.
- **Activity score** là tổng điểm chức năng của hai allele (ví dụ CYP2D6: `*1` = 1, `*4` = 0, `*1/*4` = 1). Không phải gene nào cũng dùng activity score.
- **Indeterminate**: không đủ dữ liệu/allele chưa xác định; **không** được suy ra “bình thường”.

## 4. CPIC level và khuyến nghị

CPIC cung cấp guideline theo cặp gene–thuốc. Mỗi khuyến nghị có **CPIC level** (mức độ bằng chứng/hành động):

| Level | Ý nghĩa thực dụng |
|---|---|
| A | Mạnh nhất; có thể dùng thông tin di truyền để thay đổi kê đơn/liều |
| B | Có thể dùng để thay đổi kê đơn/liều |
| C | Dữ liệu/khuyến cáo hạn chế; thường gắn với label hoặc khuyến cáo yếu |
| D | Không đủ/không có khuyến cáo thực hành |

Nguồn dữ liệu trong app là bảng public đi kèm pypgx (`recommendation-table`, `cpic-table`), không phải database CPIC tự dựng. Vì vậy:
- Luôn hiển thị **CPIC level + guideline link** (nếu có).
- Không tự thêm khuyến nghị ngoài dữ liệu.
- Không đổi CPIC level bằng suy luận.

## 5. pypgx làm gì?

pypgx 0.27.0 (public) là thư viện/CLI Python:
- Nhận VCF đã index, cắt theo vùng gene.
- Nếu VCF **fully phased** → dùng trực tiếp (`VcfFrame[Consolidated]`), **bỏ qua Beagle**.
- Nếu chưa phased → gọi Beagle (cần Java) — app này **không** đi theo nhánh đó.
- So khớp biến thể với định nghĩa allele → gọi star allele → diplotype → phenotype.
- Với chip/imputed array, dùng `run-chip-pipeline` cho từng gene.

Các bảng public quan trọng (tại thời điểm 0.27.0):

| Bảng | Số dòng | Dùng cho |
|---|---|---|
| `recommendation-table.csv` | 724 | `get_recommendation(drug, gene, phenotype, ...)` |
| `cpic-table.csv` | 518 | CPIC level, guideline URL, PMID |
| `phenotype-table.csv` | 74 | phenotype + risk label |
| `diplotype-table.csv` | 23.301 | diplotype → phenotype |

pypgx 0.27.0 hỗ trợ 88 gene. PharmCOW có catalog **58 gene** (xem §6), nhưng MVP chỉ chạy **gene của panel** — hiện là 2 gene cho panel trầm cảm.

## 5.1 Panel dược chất (MVP)

Bảng public của pypgx 0.27.0 có **59 dược chất** trong `recommendation-table` (có text khuyến nghị) và **293 dược chất** trong `cpic-table` (metadata gene–drug). Không nên đổ tất cả vào một báo cáo.

**Panel** = một nhóm bệnh/nhóm dược chất + danh sách dược chất + gene panel nhỏ:

| Thành phần | Ví dụ (MVP) |
|---|---|
| Nhóm bệnh | Trầm cảm |
| Nhóm dược chất | SSRI, TCA |
| Dược chất | citalopram, escitalopram, fluvoxamine, paroxetine, sertraline, amitriptyline, clomipramine, desipramine, doxepin, imipramine, nortriptyline, trimipramine |
| Gene | CYP2D6, CYP2C19 |
| Nguồn | pypgx public `recommendation-table` 0.27.0 |

Quy tắc:

- Chỉ chạy pypgx cho **gene trong panel**.
- Chỉ hiện **dược chất trong panel**; dược chất ngoài panel không xuất hiện trong report.
- Dược chất trong panel nhưng gene không gọi được → hiển thị `not evaluated`, không suy phenotype.
- Dược chất trong panel nhưng không có dòng CPIC khớp → “no recommendation”, không tự tạo khuyến nghị.
- Toàn bộ 58 gene / 59 dược chất public là **catalog mở rộng**, không phải MVP.

Panel khác (tim mạch, ung thư, giảm đau…) sẽ được thêm sau khi panel trầm cảm ổn định, mỗi panel cần catalog + test riêng.

## 6. 58 gene của sản phẩm

```
ABCB1 CACNA1S CFTR CYP1A1 CYP1A2 CYP1B1 CYP2A6 CYP2A13 CYP2B6
CYP2C8 CYP2C9 CYP2C19 CYP2D6 CYP2E1 CYP2F1 CYP2J2 CYP2R1 CYP2S1
CYP2W1 CYP3A4 CYP3A5 CYP3A7 CYP3A43 CYP4A11 CYP4A22 CYP4B1 CYP4F2
CYP17A1 CYP19A1 CYP26A1 DPYD F5 G6PD GSTM1 GSTP1 GSTT1 IFNL3 NAT1
NAT2 NUDT15 POR PTGIS RYR1 SLC15A2 SLC22A2 SLCO1B1 SLCO1B3 SLCO2B1
SULT1A1 TBXAS1 TPMT UGT1A1 UGT1A4 UGT2B7 UGT2B15 UGT2B17 VKORC1 XPC
```

Lưu ý: danh sách này là **scope sản phẩm**, không phải toàn bộ gene của pypgx. Muốn thêm/bớt phải sửa code + docs + test.

## 7. Các công cụ PGx khác

| Công cụ | Điểm mạnh | Vì sao không chọn cho app này |
|---|---|---|
| **pypgx / PyPGx** | Python, chip/imputed/WGS, cả GRCh37/38, có bảng public | Chọn làm engine; app wrap lại |
| **PharmCAT** | Java, guideline CPIC, phổ biến trong nghiên cứu | Nặng Java, thiên về pipeline clinical; khó nhúng vào app Python nhỏ |
| **Aldy** | Gọi allele cho WGS, nhiều gene | Tập trung WGS; không có sẵn báo cáo CPIC public |
| **Stargazer** | Tiền thân của pypgx, WGS | Không phù hợp chip/imputed bằng pypgx hiện tại |

Lý do chọn pypgx public: API/CLI rõ, xử lý được imputed array, có bảng CPIC đi kèm, hỗ trợ hai build, và không cần tự xây database khuyến nghị.

## 8. Giới hạn quan trọng

1. **Marker coverage**: array/imputed VCF có thể thiếu marker của gene → pypgx trả `Indeterminate`/không gọi được. Không được biến “không gọi được” thành “bình thường”.
2. **CNV/SV**: app **không** gọi CNV/SV; các gene như `CYP2D6`, `GSTM1`, `GSTT1` có thể chỉ phản ánh một phần. Phải hiển thị là chưa đầy đủ.
3. **HLA**: ngoài phạm vi; thuốc phụ thuộc HLA (abacavir, allopurinol, carbamazepine…) không có khuyến nghị.
4. **Public vs VN**: bảng public khác bảng/fork VN; kết quả có thể khác. Không quảng cáo “chính xác theo chuẩn VN”.
5. **Không dùng cho lâm sàng**: mọi report phải có disclaimer; không đưa lời khuyên điều trị.
6. **Phasing**: app không nhận VCF unphased; không cài Beagle/Java.
7. **Phiên bản**: pypgx 0.27 + pandas 2.x; nâng version có thể đổi kết quả.

## 9. Report hiển thị gì?

- **Gene table**: gene, diplotype, phenotype, trạng thái `called` / `not callable`.
- **Drug table**: drug, gene + phenotype, recommendation, CPIC level, guideline link.
- **Nhóm theo CPIC level** (A/B/C/Other) để dễ đọc.
- **Notes/limitations**: HLA/CNV ngoài phạm vi, indeterminate genes, dữ liệu public, non-clinical.
- Không có phần “kết luận điều trị” do app tự sinh.

## 10. Quy tắc cho người/agent đọc domain

- Không gọi một gene là “bình thường” nếu `callable = false` hoặc phenotype `Indeterminate`.
- Không tự tạo recommendation nếu không khớp bảng CPIC.
- Không đổi phenotype string (phải khớp bảng pypgx/CPIC).
- Không thêm gene ngoài scope mà không cập nhật docs/test.
- Không bỏ disclaimer “research/educational only”.

## 11. Tham chiếu

- pypgx: <https://pypgx.readthedocs.io/>
- CPIC: <https://cpicpgx.org/>
- PharmGKB: <https://www.pharmgkb.org/>
- CPIC levels/guidelines: <https://cpicpgx.org/guidelines/>
- VCF spec: <https://samtools.github.io/hts-specs/VCFv4.3.pdf>
