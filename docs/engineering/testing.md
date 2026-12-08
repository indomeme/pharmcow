# Testing strategy

- **Trạng thái:** Draft v1.0 (F002)
- **Liên quan:** [overview](../architecture/overview.md), [star.csv](../contracts/star-csv.md), [report JSON](../contracts/report-json.md)

## 1. Mục tiêu

Test đủ để bảo vệ các hợp đồng và case lỗi quan trọng, không chạy theo coverage 100%.

## 2. Tầng test

| Tầng | Vị trí | Chạy khi | Mục đích |
|---|---|---|---|
| Unit | `tests/unit/` | mọi lần | QC, parse, recommend, report data |
| Integration | `tests/integration/` | mọi lần | API + job + SQLite |
| pypgx smoke | `tests/integration/test_pypgx.py` | có fixture + pypgx | gọi star allele thật cho 1–2 gene |
| Manual | runbook | trước release | PDF layout, UI, 12 dược chất |

## 3. Fixtures

Nguồn dữ liệu chi tiết: [test-data.md](test-data.md).

```text
tests/fixtures/
├── phased.vcf.gz          # hợp lệ, fully phased, CYP2D6/CYP2C19
├── phased.vcf.gz.tbi
├── unphased.vcf.gz        # GT dùng '/'
├── missing.vcf.gz         # có './.'
├── no_index.vcf.gz        # không kèm .tbi
├── expected/
│   ├── star.csv
│   └── report.json
└── README.md
```

Quy tắc:
- VCF rất nhỏ, chỉ variant của panel.
- Không dùng dữ liệu bệnh nhân thật.
- Không commit VCF lớn; nếu cần, tạo bằng script.
- Fixture phải tái tạo được (ghi rõ nguồn/commands).

## 4. Case bắt buộc

### QC (`test_qc.py`)

- VCF hợp lệ → pass, detect GRCh38.
- `0/1` → `INPUT_UNPHASED`.
- `./.` → `INPUT_MISSING`.
- Không `.tbi`/`.csi`, không tạo được → `INPUT_NO_INDEX`.
- Không detect assembly → `ASSEMBLY_UNKNOWN`.
- > 96 sample → `INPUT_TOO_MANY_SAMPLES`.
- VCF rỗng → `INPUT_EMPTY`.

### Parse (`test_parse.py`)

- `results.zip` → `star.csv` đúng 5 cột.
- Gene không gọi được → `callable=false`, `Indeterminate`.
- Không silent-drop gene.
- Không duplicate `(sample_id, gene)`.

### Recommend (`test_recommend.py`)

- Phenotype → recommendation + CPIC level + guideline.
- Chỉ dược chất trong panel.
- Gene not callable → `not_evaluated`.
- Không có dòng CPIC → `no_recommendation`, không bịa text.

### Report (`test_report.py`)

- Build report JSON đúng schema.
- HTML render được; có disclaimer.
- PDF render được (smoke, không snapshot pixel).
- Report chỉ có 12 dược chất panel.

### API/job (`test_api.py`, `test_job.py`)

- `GET /healthz` → 200.
- Upload thiếu panel → 422.
- Upload VCF lỗi → run failed với error code.
- Run hợp lệ → `done`, có report.
- `reset_stale_runs` chuyển `running` → `failed`.

## 5. Lệnh

```bash
pixi run test
pixi run pytest -q
pixi run pytest --cov=pharmcow --cov-report=term-missing
pixi run check        # ruff + format check + pytest
```

- `pixi run check` là cổng bắt buộc trước khi báo done.
- Coverage: không đặt 100%; ưu tiên nhánh lỗi và contract.

## 6. Marker

```python
@pytest.mark.slow      # pypgx thật, có thể bỏ qua khi dev nhanh
@pytest.mark.integration
```

Chạy nhanh:

```bash
pixi run pytest -m "not slow"
```

## 7. CI/local

- Local là chính; chưa có CI ở MVP.
- `init.sh` chạy `pixi install` + `pixi run check` khi có `src/`/`tests/`.
- Test phải chạy được offline sau khi đã cài env (trừ pypgx smoke cần fixture).

## 8. Definition of done cho test

- Case lỗi quan trọng có test.
- Fixture nhỏ, không chứa dữ liệu thật.
- `pixi run check` xanh.
- Nếu đổi contract → cập nhật `expected/` + docs.
