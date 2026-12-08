# ADR-0004: Report data contract, HTML and PDF

- **Trạng thái:** Accepted
- **Ngày:** 2026-11-05
- **Liên quan:** [overview](../overview.md), [report JSON](../../contracts/report-json.md), [PRD](../../product/prd.md)

## Bối cảnh

Report cần hiển thị trên web và tải PDF. Nếu template HTML tự query DB hoặc tự tính CPIC, hai đầu ra dễ lệch nhau và khó test.

## Quyết định

- Tạo **canonical report data JSON** trước khi render.
- HTML và PDF cùng render từ JSON đó; PDF dùng WeasyPrint trên template A4.
- Report chỉ chứa **dược chất thuộc panel**; dược chất ngoài panel không xuất hiện.
- Mỗi dược chất có trạng thái:
  - `recommended` — có phenotype + dòng CPIC.
  - `not_evaluated` — gene không gọi được.
  - `no_recommendation` — không có dòng CPIC khớp.
- Luôn có disclaimer “research/educational only” và phần limitations.
- Report không chứa kết luận điều trị do app tự sinh.

## Hệ quả

- Renderer tách khỏi DB/pypgx; dễ test snapshot.
- Có thể thêm định dạng khác (JSON download) mà không đổi pipeline.
- Template phải chịu được dữ liệu thiếu (`not_evaluated`) thay vì giả định mọi gene đều gọi được.
- PDF cần font hỗ trợ tiếng Việt; kiểm tra layout A4 trước khi release.

## Phương án đã cân nhắc

| Phương án | Lý do không chọn |
|---|---|
| HTML only | Không đáp ứng yêu cầu tải PDF |
| PDF client-side | Phụ thuộc browser, khó tái lập |
| Template query DB trực tiếp | Khó test, dễ lệch HTML/PDF |

## Tham chiếu

- WeasyPrint: <https://doc.courtbouillon.org/weasyprint/stable/>
- Report JSON contract: [../../contracts/report-json.md](../../contracts/report-json.md)
