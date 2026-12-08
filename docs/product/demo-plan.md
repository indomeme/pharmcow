# Lộ trình demo cho hội đồng

- **Trạng thái:** Draft v1.0
- **Hiện tại:** F003 xong (FastAPI + SQLite + `/healthz`); F004 là bước tiếp theo
- **Mục tiêu:** demo được luồng upload → QC → pypgx → CPIC → report trong 5–7 phút, không phụ thuộc Internet

---

## 1. Demo tối thiểu phải có

| Thành phần | Mức cần |
|---|---|
| Panel | `antidepressants` — 12 dược chất, `CYP2D6` + `CYP2C19` |
| Upload | 1 VCF phased + index |
| QC | pass + ít nhất 2 case lỗi (unphased, missing/no index) |
| Star calling | pypgx 0.27 public, 2 gene |
| CPIC | 12 dược chất, CPIC level + guideline |
| Report | HTML + PDF, có gene table/drug table/limitations |
| UI | upload, trạng thái, xem/tải report |
| Kiểm chứng | `pixi run check` xanh; benchmark 1 mẫu |
| An toàn | disclaimer “not for clinical use”; indeterminate hiển thị rõ |

**Không cần trong demo:** 58 gene, HLA/CNV, auth, multi-tenant, Postgres multi-instance, deploy cloud.

---

## 2. Lộ trình 8 tuần (từ F003)

| Mốc | Tuần | Việc | Điều kiện demo |
|---|---|---|---|
| **D1** | 1 | F004: panel catalog + upload + QC gate | Upload pass; 3 case lỗi bị chặn đúng |
| **D2** | 2 | F005: pypgx adapter 1 gene + parse `star.csv` | 1 gene có diplotype/phenotype |
| **D3** | 3 | F006: chạy 2 gene panel + benchmark | Cả 2 gene chạy < 1 phút |
| **D4** | 4 | F007: CPIC mapping 12 dược chất | `report.json` đúng 12 dược chất |
| **D5** | 5 | F008: HTML/PDF từ report JSON | PDF A4 đọc được |
| **D6** | 6 | F009: UI htmx upload/progress/report | Chạy được từ browser |
| **D7** | 7 | F010: test/Docker/ổn định + freeze | `pixi run check`; 3 lần chạy sạch |
| **D8** | 8 | Rehearsal + backup | Demo 2 lần liên tiếp không lỗi |

Nếu có 17 tuần theo PLAN: D1–D6 rơi vào WP4 (tuần 8–13), D7–D8 đầu WP5 (tuần 14–15), còn 2 tuần cuối để viết thesis và dự phòng.

---

## 3. Demo script (5–7 phút)

### 0. Mở đầu (30 giây)
- Bài toán: VCF đã imputation → báo cáo PGx theo panel.
- Phạm vi: 12 dược chất trầm cảm, 2 gene; public pypgx/CPIC; **not clinical**.

### 1. Kiến trúc (30 giây)
- FastAPI + htmx, SQLite, pypgx subprocess, CPIC tables, WeasyPrint.
- Panel catalog quyết định gene/dược chất.
- Chỉ ra docs/ADR nếu hội đồng hỏi.

### 2. Happy path (3 phút)
1. Chọn panel `antidepressants`.
2. Upload `phased_antidepressants.vcf.gz`.
3. Chỉ QC pass (index, assembly, phased, missing).
4. Bấm chạy; xem stage `qc → star → recommend → report`.
5. Mở report HTML: gene table, drug table, CPIC level.
6. Tải PDF.

### 3. An toàn/giới hạn (1 phút)
- Upload VCF unphased → bị từ chối `INPUT_UNPHASED`.
- Upload VCF missing → `INPUT_MISSING`.
- Trong report: gene `Indeterminate` → dược chất `not evaluated`; disclaimer.

### 4. Kiểm chứng (1 phút)
- `pixi run check` → 3+ test pass.
- Benchmark: 2 gene < 1 phút/sample.
- Có thể mở `docs/PLAN.md`/ADR.

### 5. Kết luận (30 giây)
- Đã có gì; giới hạn; hướng mở rộng: panel khác, 58 gene, Postgres.

---

## 4. Dữ liệu demo

- **Chính:** VCF synthetic phased, chỉ variant vùng `CYP2D6`/`CYP2C19`; chạy nhanh, không lỗi mạng.
- **Phụ:** subset GIAB HG002/1000G nếu muốn chứng minh dữ liệu thật; để backup.
- **Fallback:** một run đã chạy sẵn + PDF; dùng nếu pypgx/UI lỗi tại chỗ.
- Không dùng dữ liệu bệnh nhân thật.

---

## 5. Checklist trước demo

- [ ] `pixi install` trên máy demo sạch.
- [ ] `./init.sh` chạy `pixi run check` xanh.
- [ ] `pixi run serve` mở được UI.
- [ ] Có 1 VCF phased + 1 VCF unphased + 1 VCF missing.
- [ ] Chạy happy path 3 lần liên tiếp không lỗi.
- [ ] PDF mở được, font tiếng Việt đúng, không vỡ bảng.
- [ ] Report có disclaimer + limitations.
- [ ] Có screenshot + PDF + run dự phòng (USB/local).
- [ ] Không cần Internet khi demo.
- [ ] Rehearsal 2 lần, bấm giờ.

---

## 6. Rủi ro và backup

| Rủi ro | Backup |
|---|---|
| pypgx lỗi trên VCF demo | Dùng run/PDF đã chạy sẵn; giải thích log |
| UI/htmx lỗi | Mở trực tiếp URL report/PDF |
| PDF lỗi font | Dùng PDF đã render; kiểm tra fonts trước |
| Chạy quá lâu | Panel 2 gene; không chạy 58 gene |
| Máy demo thiếu env | Mang theo `pixi` cache hoặc Docker image; test trước |
| Hội đồng hỏi ngoài scope | Trả lời bằng non-goals + ADR |

---

## 7. Câu hỏi hội đồng nên chuẩn bị

1. Vì sao chỉ 12 dược chất / 2 gene? → Panel scope, kiểm chứng được; mở rộng sau.
2. Vì sao dùng pypgx public, không fork VN? → Tái lập, public; khác biệt được ghi rõ.
3. Vì sao bắt buộc phased? → Không Java/Beagle; đảm bảo diplotype.
4. Sao không dùng 58 gene? → MVP panel; F011 post-MVP.
5. Có dùng cho lâm sàng không? → Không; disclaimer + limitations.
6. Đánh giá thế nào? → Unit/E2E, case lỗi, benchmark, PDF.
7. Postgres để làm gì? → Optional; SQLite đủ single-host.

---

## 8. Definition of demo ready

- Luồng happy path chạy từ UI, không thao tác tay ngoài upload.
- Có ít nhất 2 case lỗi demo được.
- Report HTML/PDF có dữ liệu thật từ pypgx/CPIC.
- `pixi run check` xanh; benchmark có số.
- Có backup chạy được khi offline.
- Demo 2 lần liên tiếp trong 7 phút không lỗi.
