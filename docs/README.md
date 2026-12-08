# Docs PharmCOW

Ưu tiên plan tổng thể trước; docs triển khai viết sau.

| File | Trạng thái | Nội dung |
|---|---|---|
| [PLAN.md](PLAN.md) | ✅ | Phạm vi, mục tiêu, 5 work package, milestone, tiêu chí, rủi ro |
| [product/prd.md](product/prd.md) | ✅ WP1 | User story, yêu cầu chức năng, acceptance, non-goals |
| [product/demo-plan.md](product/demo-plan.md) | ✅ | Lộ trình 8 tuần, demo script, checklist, Q&A hội đồng |
| [domain/pgx.md](domain/pgx.md) | ✅ WP1 | Star allele, phenotype, CPIC, pypgx, công cụ khác, giới hạn |
| [domain/vcf-input.md](domain/vcf-input.md) | ✅ WP1 | Yêu cầu VCF phased/indexed, QC gate, lỗi đầu vào |
| [contracts/panel-catalog.md](contracts/panel-catalog.md) | ✅ F002 | Panel antidepressants: 12 dược chất, gene, schema CSV |
| [REFERENCES.md](REFERENCES.md) | ✅ | Chỉ mục nguồn/link, số liệu, gợi ý BibTeX |
| [architecture/overview.md](architecture/overview.md) | ✅ F002 | Cấu trúc codebase MVP, module, API, DB schema |
| [architecture/adr/](architecture/adr/) | ✅ F002 | 0001 pypgx/phased-only, 0002 process model, 0003 storage, 0004 report |
| [contracts/star-csv.md](contracts/star-csv.md) | ✅ F002 | Canonical star-call table |
| [contracts/report-json.md](contracts/report-json.md) | ✅ F002 | Canonical report data cho HTML/PDF |
| [contracts/database.md](contracts/database.md) | ✅ F002 | Schema runs/samples/reports |
| [engineering/testing.md](engineering/testing.md) | ✅ F002 | Test pyramid, fixtures, case bắt buộc |
| [engineering/test-data.md](engineering/test-data.md) | ✅ F004 | Nguồn synthetic/public, subset, license, fixture layout |
| [engineering/runbook.md](engineering/runbook.md) | ✅ F002 | Setup, chạy app, VCF, lỗi thường gặp |
| `tasks/` | ⏳ | Mỗi task triển khai một file |

Nguồn của plan: file DATN của bạn (mục 3–4), hiện là `PGNV - Nguyễn Anh Tuấn - 20204930.xlsx`.

> Docs dùng tiếng Việt; thuật ngữ kỹ thuật (star allele, diplotype, phasing, CPIC level…) giữ nguyên tiếng Anh để khớp code và tài liệu tham khảo.
