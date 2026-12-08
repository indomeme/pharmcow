# VCF input contract

- **Trạng thái:** Draft v0.1 (WP1)
- **Liên quan:** [PRD](../product/prd.md), [PGx domain](pgx.md)

PharmCOW chỉ nhận VCF đã qua imputation và **fully phased**. Tài liệu này định nghĩa điều kiện đầu vào, QC gate và lỗi tương ứng.

---

## 1. Yêu cầu tối thiểu

| Thuộc tính | Yêu cầu |
|---|---|
| Định dạng | VCFv4.x, **bgzip** (`.vcf.gz`) |
| Index | `.tbi` hoặc `.csi`; nếu thiếu, app thử tạo (chỉ khi đã bgzip) |
| Phasing | **Fully phased**: mọi GT dùng `\|`, không dùng `/` |
| Missing | Không có GT `./.` hoặc `.\|.` |
| Assembly | GRCh37 hoặc GRCh38; detect hoặc người dùng chọn |
| Sample | 1–96 sample/lần chạy |
| Biến thể | SNV/indel nhỏ; không cần CNV/SV |
| Kích thước | Thực tế vài trăm MB đến vài GB; không giới hạn cứng ở MVP |

App **không** nhận:
- VCF unphased (không có Beagle/Java).
- VCF chỉ có `DS` mà không có `GT`.
- BAM/CRAM, FASTA, file CSV star allele.
- Nhiều file VCF trong một run.

## 2. Phasing

pypgx chỉ bỏ qua Beagle khi VCF đã fully phased. Nếu chưa:
- pypgx sẽ gọi Beagle → cần Java + panel 1KGP.
- App không cài hai thứ này, nên **từ chối sớm** thay vì lỗi khó hiểu.

Kiểm tra:

```bash
# In GT từng sample; dòng nào có '/' là unphased
bcftools query -f '[%GT\n]' sample.vcf.gz | grep -v '|' | head
```

Nếu lệnh trên trả về dòng nào → `INPUT_UNPHASED`.

Lưu ý: VCF từ minimac4 thường đã phased (`0|1`), nhưng vẫn phải kiểm tra vì có thể bị trộn hoặc qua tool khác.

## 3. Missing genotype

- Missing được biểu diễn `./.` hoặc `.\|.`.
- Với dữ liệu imputed, mọi vị trí thường đã có call; nếu còn missing, nên lọc/impute lại trước khi upload.

Kiểm tra:

```bash
bcftools query -f '[%GT\n]' sample.vcf.gz | grep '\.' | head
```

Nếu có → `INPUT_MISSING`.

Có thể tạo bản sạch (loại bỏ site có missing) trước khi upload:

```bash
bcftools view -g ^miss -Oz -o clean.vcf.gz sample.vcf.gz
bcftools index -t clean.vcf.gz
```

## 4. Index

- Bắt buộc để pypgx đọc theo vùng gene.
- Nếu file đã bgzip mà thiếu `.tbi/.csi`, app có thể tạo bằng `pysam.tabix_index`.
- Nếu file là gzip thường (không bgzip), không tạo được index → `INPUT_NO_INDEX`.

```bash
bcftools index -t sample.vcf.gz        # .tbi
# hoặc
bcftools index sample.vcf.gz           # .csi
```

## 5. Assembly và contig naming

- Hỗ trợ **GRCh37** và **GRCh38**.
- Detect theo:
  1. độ dài contig `chr1` (GRCh38: 248.956.422; GRCh37: 249.250.621);
  2. `##contig` có `length=` (nếu có);
  3. text `##reference` (`GRCh38`, `hg38`, `NCBI38`, `genome-version-ncbi(38)`, `human_g1k_v37`…);
  4. người dùng chọn thủ công.
- VCF từ Minimac4 thường chỉ có `##contig=<ID=chr1>` **không kèm length**, nhưng có `##reference=NCBI38` — vẫn detect được.
- Nếu không detect được → `ASSEMBLY_UNKNOWN`, yêu cầu chọn.
- Không tự liftover.
- Chấp nhận `chr1` hoặc `1` miễn nhất quán; pypgx xử lý prefix, nhưng app nên chuẩn hóa/ghi lại.

Kiểm tra:

```bash
bcftools view -h sample.vcf.gz | grep -E '^##(reference|contig=<ID=chr?1,)'
```

## 6. Sample và barcode

- Mỗi sample trong VCF là một barcode.
- Tên sample không nên chứa khoảng trắng/ký tự lạ; nếu có, app vẫn hiển thị nhưng có thể khó đọc.
- Nhiều sample trong 1 VCF: app tạo nhiều report, mỗi sample một report.
- Tối đa 96 sample/lần (giới hạn MVP).

Kiểm tra:

```bash
bcftools query -l sample.vcf.gz
```

## 7. Biến thể và chuẩn hóa

- pypgx so khớp theo vị trí/allele; VCF nên được chuẩn hóa (left-align, split multiallelic) nếu có thể.
- Site trùng lặp có thể bị pypgx cảnh báo và bỏ bớt.
- Multiallelic: nên `bcftools norm -m-` trước khi upload nếu pipeline tạo ra nhiều ALT.
- App không xử lý structural variant/CNV.

```bash
bcftools norm -m- -f reference.fa -Oz -o normalized.vcf.gz sample.vcf.gz
```

(Không bắt buộc nếu VCF đã sạch; chỉ dùng khi cần.)

## 8. QC gate

| Check | Cách kiểm tra | Ngưỡng / hành động |
|---|---|---|
| Đọc được VCF | header parse | fail → `INPUT_INVALID_VCF` |
| Có sample | `bcftools query -l` | 0 → `INPUT_INVALID_VCF` |
| Số sample | đếm sample | > 96 → `INPUT_TOO_MANY_SAMPLES` |
| Index | `.tbi`/`.csi` hoặc tạo được | fail → `INPUT_NO_INDEX` |
| Assembly | contig length/header | không rõ → `ASSEMBLY_UNKNOWN` |
| Phasing | mọi GT có `\|` | có `/` → `INPUT_UNPHASED` |
| Missing | không có `./.` | có → `INPUT_MISSING` |
| Có biến thể | `bcftools view -H \| head` | rỗng → `INPUT_EMPTY` |

Các check này chạy **trước** khi gọi pypgx để tránh tốn thời gian vô ích.

Lưu ý: marker coverage / gene không gọi được được đánh giá theo **gene của panel** (MVP: CYP2D6, CYP2C19), không phải toàn bộ 58 gene. VCF vẫn phải phased/indexed trên toàn file.

## 9. Ví dụ hợp lệ / không hợp lệ

### Hợp lệ

```text
##fileformat=VCFv4.2
##reference=GRCh38
##contig=<ID=chr1,length=248956422>
#CHROM POS ID REF ALT QUAL FILTER INFO FORMAT SAMPLE1
chr1   100 .  A   G   .    PASS   .    GT     0|1
```

- bgzip + `.tbi`
- GT phased, không missing
- assembly detect được

### Không hợp lệ

| Trường hợp | Lỗi |
|---|---|
| `0/1` | `INPUT_UNPHASED` |
| `./.` | `INPUT_MISSING` |
| `.vcf` chưa bgzip | `INPUT_NO_INDEX` |
| `##contig` không có length, `##reference` lạ | `ASSEMBLY_UNKNOWN` (yêu cầu chọn) |
| 200 sample | `INPUT_TOO_MANY_SAMPLES` |
| VCF rỗng | `INPUT_EMPTY` |

## 10. Lệnh kiểm tra nhanh

```bash
# thông tin chung
bcftools view -h sample.vcf.gz | head
bcftools query -l sample.vcf.gz | wc -l

# phasing / missing
bcftools query -f '[%GT\n]' sample.vcf.gz | grep -v '|' | head    # phải rỗng
bcftools query -f '[%GT\n]' sample.vcf.gz | grep '\.' | head      # phải rỗng

# index
ls -l sample.vcf.gz.tbi sample.vcf.gz.csi 2>/dev/null
```

## 11. Lưu trữ và riêng tư

- VCF được lưu local dưới `data/uploads/{run_id}/`.
- Không upload lên cloud; không gửi ra ngoài.
- Không commit VCF/PDF vào git.
- Có thể xóa run để giải phóng dung lượng (nếu tính năng xóa được bật).
- Không log nội dung genotype; chỉ log metadata/trạng thái.

## 12. Ghi chú cho agent

- Không “sửa nhẹ” VCF để qua QC mà không ghi lại.
- Không tự thêm bước phasing/Java.
- Không bỏ qua check phasing/missing để chạy nhanh.
- Nếu thay đổi quy tắc đầu vào, cập nhật file này + test fixture + PRD.
