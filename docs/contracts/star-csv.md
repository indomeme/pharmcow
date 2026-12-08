# Contract: `star.csv`

- **Trạng thái:** Draft v1.0 (F002)
- **Liên quan:** [panel catalog](panel-catalog.md), [ADR-0001](../architecture/adr/0001-public-pypgx-phased-only.md)

## 1. Mục đích

`star.csv` là **canonical star-call table** cho một run, được tạo từ kết quả pypgx. Report và test đọc file này thay vì phụ thuộc trực tiếp vào `results.zip`.

## 2. Vị trí

```text
data/runs/{run_id}/star.csv
```

- Một file cho cả run; mỗi sample × gene là một dòng.
- Với panel antidepressants: 2 dòng/sample (`CYP2D6`, `CYP2C19`).

## 3. Cột

| Cột | Kiểu | Bắt buộc | Ý nghĩa |
|---|---|---|---|
| `sample_id` | string | có | barcode/sample name từ VCF |
| `gene` | string | có | gene trong panel |
| `diplotype` | string | có thể rỗng | ví dụ `*1/*4`; rỗng nếu not callable |
| `phenotype` | string | có | ví dụ `Intermediate Metabolizer`; `Indeterminate` nếu not callable |
| `callable` | bool | có | `true` / `false` |

Header chính xác:

```csv
sample_id,gene,diplotype,phenotype,callable
```

## 4. Ví dụ

```csv
sample_id,gene,diplotype,phenotype,callable
SAMPLE1,CYP2D6,*1/*4,Intermediate Metabolizer,true
SAMPLE1,CYP2C19,*1/*17,Rapid Metabolizer,true
SAMPLE2,CYP2D6,,Indeterminate,false
SAMPLE2,CYP2C19,*1/*1,Normal Metabolizer,true
```

## 5. Quy tắc

1. Mỗi cặp `(sample_id, gene)` chỉ xuất hiện một lần.
2. Mọi gene trong panel phải có dòng, kể cả khi không gọi được.
3. `callable = true` ⇒ `diplotype` không rỗng. `phenotype` **có thể** là `Indeterminate` nếu pypgx gọi được diplotype nhưng chưa đủ chắc chắn về phenotype.
4. `callable = false` ⇒ `diplotype = ""`, `phenotype = "Indeterminate"` (pypgx không trả genotype).
5. Không tự suy phenotype từ genotype nếu pypgx không trả.
6. Không đổi casing/thuật ngữ phenotype; giữ nguyên theo pypgx/CPIC.
7. UTF-8, dấu phẩy, không có index column.

## 6. Mapping từ pypgx

pypgx `results.zip` chứa `data.tsv` với các cột dạng `Index, Gene, Genotype, Phenotype`.

| pypgx | `star.csv` |
|---|---|
| `Gene` | `gene` |
| `Genotype` | `diplotype` |
| `Phenotype` | `phenotype` |
| có genotype + phenotype | `callable=true` |
| thiếu/không gọi được | `callable=false`, `Indeterminate` |

Nếu pypgx trả nhiều dòng cho cùng gene (hiếm), chỉ chấp nhận một dòng canonical; ghi log và fail nếu không resolve được.

## 7. Validation

- Header đúng thứ tự.
- `gene` thuộc panel.
- `callable` parse được boolean.
- Không có dòng trùng.
- Số dòng = `số sample × số gene panel`.
- File phải đọc được bằng `csv.DictReader`.

## 8. Ghi chú

- `star.csv` là **output contract**, không phải input.
- Không thêm cột tùy ý nếu chưa cập nhật docs + test.
- Report dùng dữ liệu này; nếu đổi contract phải cập nhật `report-json.md` và test.
