# Contract: report JSON

- **Trạng thái:** Draft v1.0 (F002)
- **Liên quan:** [ADR-0004](../architecture/adr/0004-report-contract.md), [panel catalog](panel-catalog.md), [star.csv](star-csv.md)

## 1. Mục đích

Report JSON là **canonical data** cho HTML và PDF. Renderer không query DB, không gọi pypgx, không tự tính CPIC.

## 2. Vị trí

```text
data/reports/{run_id}/{sample_id}.json
```

Cùng bộ dữ liệu dùng cho:

```text
data/reports/{run_id}/{sample_id}.html
data/reports/{run_id}/{sample_id}.pdf
```

## 3. Schema

```json
{
  "schema_version": "1.0",
  "generated_at": "2026-11-05T10:00:00Z",
  "panel": {
    "id": "antidepressants",
    "name": "Antidepressants",
    "source_version": "0.27.0"
  },
  "sample": {
    "id": "SAMPLE1",
    "run_id": "run_abc"
  },
  "assembly": "GRCh38",
  "genes": [
    {
      "gene": "CYP2D6",
      "diplotype": "*1/*4",
      "phenotype": "Intermediate Metabolizer",
      "callable": true
    },
    {
      "gene": "CYP2C19",
      "diplotype": "",
      "phenotype": "Indeterminate",
      "callable": false
    }
  ],
  "drugs": [
    {
      "drug": "amitriptyline",
      "drug_class": "TCA",
      "genes": ["CYP2C19", "CYP2D6"],
      "status": "not_evaluated",
      "phenotypes": {
        "CYP2C19": "Indeterminate",
        "CYP2D6": "Intermediate Metabolizer"
      },
      "recommendation": null,
      "cpic_level": null,
      "guideline_url": null,
      "pmid": null
    },
    {
      "drug": "citalopram",
      "drug_class": "SSRI",
      "genes": ["CYP2C19"],
      "status": "recommended",
      "phenotypes": {
        "CYP2C19": "Normal Metabolizer"
      },
      "recommendation": "No adjustment recommended.",
      "cpic_level": "A",
      "guideline_url": "https://cpicpgx.org/guidelines/...",
      "pmid": "12345678"
    }
  ],
  "gene_errors": {},
  "versions": {
    "pypgx": "0.27.0",
    "pandas": "2.3.3",
    "panel_catalog": "2026-11-05"
  },
  "disclaimer": "Research/educational use only. Not for clinical use.",
  "limitations": [
    "HLA and CNV/SV are out of scope.",
    "Results depend on public pypgx/CPIC data.",
    "Indeterminate genes are not normal."
  ]
}
```

## 4. Quy tắc

1. `genes` chứa **mọi gene panel**, kể cả `callable=false`.
2. `gene_errors` là map gene → lỗi pypgx (rỗng nếu không có).
2. `drugs` chứa **mọi dược chất panel**; không bỏ dòng.
3. `status` chỉ nhận:
   - `recommended`: có recommendation + CPIC level.
   - `not_evaluated`: ít nhất một gene cần thiết không callable.
   - `no_recommendation`: gene callable nhưng không có dòng CPIC khớp.
4. `recommendation` chỉ khác `null` khi `status=recommended`.
5. Không tự sinh recommendation/CPIC level nếu không có nguồn.
6. `phenotypes` giữ đúng giá trị từ `star.csv`.
7. Luôn có `disclaimer` và `limitations`.
8. Không chứa HTML; escape ở template.
9. Số dược chất = số dòng panel catalog đang active (MVP: 12).

## 5. Mapping từ `star.csv`

- `genes` lấy trực tiếp các dòng của sample.
- `drugs` join panel catalog với `star.csv`:
  - gene thiếu/không callable → `not_evaluated`.
  - đủ gene + có dòng CPIC → `recommended`.
  - đủ gene + không có dòng CPIC → `no_recommendation`.

## 6. Validation

- `schema_version` khớp version renderer.
- `panel.id` khớp panel đã chọn.
- `sample.id` khớp run.
- `genes` không trùng gene.
- `drugs` không trùng drug.
- `status=recommended` ⇒ `recommendation` và `cpic_level` không null.
- JSON serialize được, UTF-8, không NaN.

## 7. Ghi chú

- Đây là contract nội bộ; có thể export JSON cho người dùng sau này.
- Đổi field phải cập nhật `report-json.md`, test và template.
