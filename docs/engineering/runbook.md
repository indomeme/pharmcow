# Runbook

- **Trạng thái:** Draft v1.0 (F002)
- **Liên quan:** [PLAN](../PLAN.md), [PRD](../product/prd.md), [testing](testing.md)

## 1. Yêu cầu

- Linux (MVP), pixi đã cài.
- Python 3.12.16 trong pixi env.
- `bcftools` / `pysam` (có trong env).
- VCF đã imputation, **bgzip + index + fully phased**, GRCh37/GRCh38.

## 2. Cài đặt

```bash
pixi install
./init.sh
```

- `init.sh` kiểm tra docs, chạy `pixi install`.
- Khi có `src/`/`tests/`, `init.sh` chạy thêm `pixi run check`.

## 3. Chạy app

```bash
pixi run serve
```

Mở: <http://127.0.0.1:8000>

- `GET /healthz` kiểm tra app.
- Chọn panel `antidepressants`, upload VCF.

## 4. Chuẩn bị VCF

```bash
# nếu file chưa bgzip
bcftools view -Oz -o input.vcf.gz input.vcf

# tạo index
bcftools index -t input.vcf.gz

# kiểm tra phased + missing
bcftools query -f '[%GT\n]' input.vcf.gz | grep -v '|' | head   # phải rỗng
bcftools query -f '[%GT\n]' input.vcf.gz | grep '\.' | head     # phải rỗng

# xem sample
bcftools query -l input.vcf.gz
```

Nếu có dòng ở hai lệnh grep → sửa dữ liệu trước khi upload.

## 5. Chạy panel

- Panel MVP: `antidepressants` — 12 dược chất, gene `CYP2D6`, `CYP2C19`.
- Thời gian dự kiến: < 1 phút/sample trên máy test.
- Theo dõi trạng thái trên UI; hoặc:

```bash
curl -s http://127.0.0.1:8000/runs/{run_id}/status
```

## 6. Output

```text
data/runs/{run_id}/star.csv
data/reports/{run_id}/{sample_id}.html
data/reports/{run_id}/{sample_id}.pdf
```

- Mở HTML/PDF từ UI.
- PDF A4; nếu font lỗi, cài font hỗ trợ tiếng Việt (env đã có `fonts-conda-ecosystem`).

## 7. Lỗi thường gặp

| Lỗi | Nguyên nhân | Cách xử lý |
|---|---|---|
| `INPUT_UNPHASED` | GT dùng `/` | phase lại VCF |
| `INPUT_MISSING` | có `./.` | lọc/impute lại |
| `INPUT_NO_INDEX` | thiếu `.tbi/.csi` | `bcftools index` |
| `ASSEMBLY_UNKNOWN` | không detect build | chọn GRCh37/GRCh38 |
| `PANEL_UNKNOWN` | panel không có | chọn `antidepressants` |
| `TOOL_FAILED` | pypgx/WeasyPrint lỗi | xem log run |
| PDF trắng/font sai | thiếu font | kiểm tra `fonts-conda-ecosystem` |

Log:

```text
data/runs/{run_id}/logs/{gene}.log
```

## 8. Docker

```bash
docker build -t pharmcow .
docker volume create pharmcow-data
docker run --rm -p 127.0.0.1:8000:8000 -v pharmcow-data:/app/data pharmcow
```

- Image dùng `pixi install --locked`, user `appuser`, healthcheck `/healthz`.
- Data nằm trong volume `/app/data`; bỏ volume để chạy ephemeral.
- Đã kiểm chứng: build OK, `/healthz` 200, upload panel → report PDF A4 2 trang.

## 9. Postgres (optional)

```bash
docker run --name pharmcow-pg -e POSTGRES_USER=pharmcow \
  -e POSTGRES_PASSWORD=pharmcow -e POSTGRES_DB=pharmcow \
  -p 127.0.0.1:5432:5432 -d postgres:16-alpine

export PHARMCOW_DATABASE_URL='postgresql+psycopg://pharmcow:pharmcow@127.0.0.1:5432/pharmcow'
pixi run serve
```

- Schema tạo bằng `create_all` (MVP); bảng `runs`, `samples`, `reports`.
- Đã kiểm chứng: upload → done → report trên Postgres.
- File VCF/PDF vẫn ở `data/`; nhiều instance cần shared storage.

## 10. Dọn dẹp

- Xóa run qua UI (F010) hoặc xóa thủ công:
  - DB record `runs`, `samples`, `reports`.
  - thư mục `data/uploads/{run_id}`, `data/runs/{run_id}`, `data/reports/{run_id}`.

## 11. Giới hạn

- Research/educational only; không dùng cho lâm sàng.
- Không hỗ trợ VCF unphased, HLA, CNV/SV.
- Public pypgx/CPIC data có thể khác dữ liệu VN.
