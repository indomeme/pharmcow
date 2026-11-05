# Panel catalog contract

- **Trạng thái:** Draft v0.1 (F002)
- **Liên quan:** [PLAN](../PLAN.md), [PRD](../product/prd.md), [PGx domain](../domain/pgx.md)

## 1. Mục đích

Một **panel** gói lại phạm vi báo cáo:

```
panel = nhóm bệnh/nhóm dược chất + danh sách dược chất + gene panel + nguồn dữ liệu
```

Panel quyết định:
- pypgx chạy gene nào;
- report hiện dược chất nào;
- version nào được ghi vào report để tái lập.

## 2. Panel MVP: Antidepressants

| Nhóm | Dược chất | Gene |
|---|---|---|
| SSRI | citalopram, escitalopram, fluvoxamine, paroxetine, sertraline | CYP2D6, CYP2C19 |
| TCA | amitriptyline, clomipramine, desipramine, doxepin, imipramine, nortriptyline, trimipramine | CYP2D6, CYP2C19 |

- **12 dược chất**, **2 gene**.
- Nguồn khuyến nghị: `pypgx==0.27.0`, `recommendation-table.csv` (public).
- Tên dược chất lấy từ cột `Drug`; CPIC level/guideline lấy từ `cpic-table.csv`.
- Nhãn `SSRI`/`TCA` do đồ án gán, không có trong bảng pypgx.
- Đây là panel duy nhất của MVP; panel khác là mở rộng post-MVP.

## 3. Schema (dự kiến)

File: `data/catalogs/panels.csv` (hoặc `src/pharmcow/catalogs/panels.csv`).

| Cột | Kiểu | Ghi chú |
|---|---|---|
| `panel_id` | string | slug, ví dụ `antidepressants` |
| `panel_name` | string | “Antidepressants” |
| `disease_group` | string | “Depression” |
| `drug_class` | string | “SSRI”, “TCA” |
| `drug` | string | tên dược chất, khớp pypgx `Drug` |
| `genes` | string | danh sách gene, phân tách `;` |
| `source` | string | `pypgx-recommendation-table` |
| `source_version` | string | `0.27.0` |
| `active` | bool | `true` cho MVP |

Mỗi dòng = một dược chất. Gene của panel là hợp (union) các gene trong các dòng.

### Ví dụ

```csv
panel_id,panel_name,disease_group,drug_class,drug,genes,source,source_version,active
antidepressants,Antidepressants,Depression,SSRI,citalopram,CYP2C19,pypgx-recommendation-table,0.27.0,true
antidepressants,Antidepressants,Depression,SSRI,escitalopram,CYP2C19,pypgx-recommendation-table,0.27.0,true
antidepressants,Antidepressants,Depression,SSRI,fluvoxamine,CYP2D6,pypgx-recommendation-table,0.27.0,true
antidepressants,Antidepressants,Depression,SSRI,paroxetine,CYP2D6,pypgx-recommendation-table,0.27.0,true
antidepressants,Antidepressants,Depression,SSRI,sertraline,CYP2C19,pypgx-recommendation-table,0.27.0,true
antidepressants,Antidepressants,Depression,TCA,amitriptyline,CYP2C19;CYP2D6,pypgx-recommendation-table,0.27.0,true
antidepressants,Antidepressants,Depression,TCA,clomipramine,CYP2C19;CYP2D6,pypgx-recommendation-table,0.27.0,true
antidepressants,Antidepressants,Depression,TCA,desipramine,CYP2D6,pypgx-recommendation-table,0.27.0,true
antidepressants,Antidepressants,Depression,TCA,doxepin,CYP2C19;CYP2D6,pypgx-recommendation-table,0.27.0,true
antidepressants,Antidepressants,Depression,TCA,imipramine,CYP2C19;CYP2D6,pypgx-recommendation-table,0.27.0,true
antidepressants,Antidepressants,Depression,TCA,nortriptyline,CYP2D6,pypgx-recommendation-table,0.27.0,true
antidepressants,Antidepressants,Depression,TCA,trimipramine,CYP2C19;CYP2D6,pypgx-recommendation-table,0.27.0,true
```

## 4. Quy tắc report

1. Chỉ chạy pypgx cho **gene union của panel**.
2. Chỉ hiện **dược chất thuộc panel**; dược chất ngoài panel không xuất hiện.
3. Dược chất trong panel + gene gọi được + có dòng CPIC → hiện recommendation.
4. Dược chất trong panel + gene không gọi được → `not evaluated`.
5. Dược chất trong panel + không có dòng CPIC khớp → `no recommendation`, không tự tạo text.
6. Report phải ghi `panel_id`, `panel_name`, `source_version`.

## 5. Validation

- `panel_id` duy nhất; mỗi cặp `(panel_id, drug)` không trùng.
- Mỗi dòng có ít nhất 1 gene.
- Gene phải nằm trong pypgx 0.27 hỗ trợ.
- `source_version` phải khớp version đang cài.
- Nếu thêm dược chất mới, phải có dòng tương ứng trong `recommendation-table` hoặc ghi rõ `no recommendation`.

## 6. Panel mở rộng (post-MVP)

Ví dụ, chưa làm trong MVP:
- Tim mạch: clopidogrel (CYP2C19), statins (SLCO1B1), warfarin (CYP2C9, VKORC1…).
- Ung thư: capecitabine/fluorouracil (DPYD), azathioprine/mercaptopurine (TPMT, NUDT15), tamoxifen (CYP2D6).
- Giảm đau: codeine, tramadol (CYP2D6).
- Nhiễm trùng: voriconazole (CYP2C19), efavirenz (CYP2B6).

Mỗi panel mới cần: catalog, test fixture, report snapshot, cập nhật PRD.

## 7. Câu hỏi mở

- Một run chỉ 1 panel hay cho chọn nhiều panel?
- Có cần nhóm dược chất ở cấp nhỏ hơn (SSRI/TCA) trong report không?
- Có cần `drug_id` ổn định ngoài tên hiển thị không?
