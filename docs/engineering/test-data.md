# Nguồn dữ liệu test

- **Trạng thái:** Draft v1.0 (F004)
- **Liên quan:** [testing](testing.md), [VCF input](../domain/vcf-input.md), [star.csv](../contracts/star-csv.md)

## 1. Nguyên tắc

- Không dùng dữ liệu bệnh nhân thật.
- Ưu tiên **synthetic** cho test logic; dùng **public sample** cho smoke test pypgx.
- Không commit VCF lớn; chỉ commit subset nhỏ hoặc script tải + checksum.
- Ghi rõ nguồn, version, license, ngày tải trong `tests/fixtures/README.md`.
- Không dùng controlled-access data (dbGaP/EGA) nếu chưa có quyền.

## 2. Dữ liệu synthetic (chính cho F004)

Tự tạo bằng `pysam`/`bcftools`, không cần Internet:

| Fixture | Mục đích |
|---|---|
| `phased.vcf.gz` | QC pass; GT `0|1` |
| `unphased.vcf.gz` | QC fail `INPUT_UNPHASED`; GT `0/1` |
| `missing.vcf.gz` | QC fail `INPUT_MISSING`; GT `./.` |
| `no_index.vcf.gz` | QC fail `INPUT_NO_INDEX` |
| `empty.vcf.gz` | QC fail `INPUT_EMPTY` |
| `too_many.vcf.gz` | > 96 sample → `INPUT_TOO_MANY_SAMPLES` |

Đặc điểm:
- Chỉ cần header contig `chr10`/`chr22`, sample, và vài variant nằm trong vùng `CYP2C19`/`CYP2D6`.
- Không cần đúng star allele; F004 chỉ test QC.
- Có thể build bằng script `tests/fixtures/build_fixtures.py` (F004).
- Dung lượng vài KB; commit được.

## 3. Dữ liệu public cho pypgx smoke

### 3.1 GIAB HG002 (khuyến nghị)

- **Nguồn:** GIAB Ashkenazi Trio, HG002/NA24385.
- **Ưu điểm:** một sample, public, có bản GRCh37/GRCh38; VCF benchmark nhỏ hơn WGS đầy đủ.
- **Dùng cho:** subset vùng `CYP2D6`, `CYP2C19`; chạy pypgx thật; lưu `star.csv` làm golden.
- **Cần kiểm tra:** VCF đã phased chưa; nếu chưa, dùng 1000G hoặc phase riêng.
- **URL thư mục:**
  <https://ftp-trace.ncbi.nlm.nih.gov/ReferenceSamples/giab/release/AshkenazimTrio/HG002_NA24385_son/latest/GRCh38/>
- **File thường dùng:** `HG002_GRCh38_1_22_v4.2.1_benchmark.vcf.gz` + `.tbi` (kiểm tra tên thực tế trong thư mục).

### 3.2 1000 Genomes high-coverage (GRCh38)

- **Nguồn:** 1000G 3202 samples, phased SNV/INDEL.
- **Ưu điểm:** đã phased rõ ràng; nhiều sample.
- **Nhược điểm:** file theo chromosome rất lớn; phải subset remote/local.
- **URL:**
  <https://ftp.1000genomes.ebi.ac.uk/vol1/ftp/data_collections/1000G_2504_high_coverage/working/20220422_3202_phased_SNV_INDEL_SV/>
- **File pattern:** `1kGP_high_coverage_Illumina.chr19.filtered.SNV_INDEL_SV_phased_panel.vcf.gz` (+ `.tbi`).

### 3.3 1000 Genomes phase 3 (GRCh37)

- **URL:** <https://ftp.1000genomes.ebi.ac.uk/vol1/ftp/release/20130502/>
- **Dùng khi** cần test GRCh37.
- **Lưu ý:** đây là WGS, không phải imputed array; pypgx vẫn có thể dùng để smoke, nhưng không đại diện dữ liệu chip.

### 3.4 PharmCAT test resources

- **URL:** <https://github.com/PharmGKB/PharmCAT/tree/main/src/test/resources/org/pharmgkb/pharmcat>
- **File hữu ích:**
  - `100samples.vcf.bgz` — nhiều sample, PGx.
  - `PharmCATTest-cyp2c19MissingPositions.vcf` — case thiếu vị trí.
  - `PipelineTest-phaseSet.vcf` — test phase set.
- **Lưu ý:** kiểm tra license và phasing trước khi dùng; không phải tất cả file đều fully phased.

### 3.5 pypgx test-data

- **URL:** <https://github.com/sbslee/pypgx/tree/master/test-data>
- Chỉ có `CYP4F2-GRCh37/38.zip` (không thuộc panel).
- **Dùng cho:** test cơ chế adapter/parse, không dùng để test panel trầm cảm.

## 4. Dữ liệu CPIC/khuyến nghị

Không tải thêm:
- `recommendation-table.csv`, `cpic-table.csv`, `phenotype-table.csv`, `diplotype-table.csv` đã có trong pypgx 0.27.0.
- Test recommend dùng bảng này + `star.csv` synthetic.

## 5. Expected output

- `star.csv` golden: tạo bằng pypgx trên fixture public, **không viết tay**.
- `report.json` golden: tạo từ `star.csv` + panel catalog; review thủ công một lần.
- Nếu pypgx version đổi → regenerate golden và ghi lý do.

## 6. Cách lấy và subset

Ví dụ 1000G:

```bash
URL='https://ftp.1000genomes.ebi.ac.uk/vol1/ftp/data_collections/1000G_2504_high_coverage/working/20220422_3202_phased_SNV_INDEL_SV/1kGP_high_coverage_Illumina.chr10.filtered.SNV_INDEL_SV_phased_panel.vcf.gz'

# xem sample
bcftools query -l "$URL" | head

# subset 1 sample + vùng CYP2C19 (GRCh38: chr10 ~94.76-94.80 Mb)
bcftools view -s SAMPLE -r chr10:94760000-94800000 "$URL" -Oz -o cyp2c19.vcf.gz
bcftools index -t cyp2c19.vcf.gz
```

GIAB:

```bash
BASE='https://ftp-trace.ncbi.nlm.nih.gov/ReferenceSamples/giab/release/AshkenazimTrio/HG002_NA24385_son/latest/GRCh38'
# tải file benchmark + .tbi, sau đó:
# CYP2D6 (GRCh38: chr22 ~42.15-42.20 Mb)
bcftools view -r chr22:42150000-42200000 -Oz -o cyp2d6.vcf.gz HG002_GRCh38_1_22_v4.2.1_benchmark.vcf.gz
bcftools index -t cyp2d6.vcf.gz

# CYP2C19 (GRCh38: chr10 ~94.76-94.80 Mb)
bcftools view -r chr10:94760000-94800000 -Oz -o cyp2c19.vcf.gz HG002_GRCh38_1_22_v4.2.1_benchmark.vcf.gz
bcftools index -t cyp2c19.vcf.gz
```

Sau khi subset:

```bash
bcftools query -f '[%GT\n]' cyp2d6.vcf.gz | grep -v '|' | head   # phải rỗng
bcftools query -f '[%GT\n]' cyp2d6.vcf.gz | grep '\.' | head     # phải rỗng
```

## 7. Không dùng

- Dữ liệu bệnh nhân thật, dữ liệu VN chưa ẩn danh.
- dbGaP/EGA controlled access.
- VCF quá lớn commit trực tiếp.
- Nguồn không rõ license hoặc không tái lập được.

## 8. Layout fixture

```text
tests/fixtures/
├── synthetic/          # tự tạo, commit
│   ├── phased.vcf.gz
│   ├── unphased.vcf.gz
│   ├── missing.vcf.gz
│   └── no_index.vcf.gz
├── public/             # subset nhỏ, commit nếu license cho phép
│   └── README.md       # URL, version, checksum, ngày tải
└── expected/
    ├── star.csv
    └── report.json
```

`data/` vẫn là nơi chứa dữ liệu runtime; không commit.
