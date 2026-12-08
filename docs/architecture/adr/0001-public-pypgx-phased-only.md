# ADR-0001: Public pypgx 0.27 and phased-only VCF

- **Trạng thái:** Accepted
- **Ngày:** 2026-11-05
- **Liên quan:** [PLAN](../../PLAN.md), [PRD](../../product/prd.md), [VCF input](../../domain/vcf-input.md)

## Bối cảnh

Cần một engine gọi star allele cho panel trầm cảm (`CYP2D6`, `CYP2C19`) từ VCF đã imputation. Có ba hướng:

1. Dùng **pypgx public** (PyPI).
2. Dùng fork/bảng riêng VN (không còn public, khó tái lập).
3. Tự viết caller.

pypgx có thể tự phase bằng Beagle nếu VCF chưa phased, nhưng Beagle cần Java + panel 1KGP — hai thứ này làm app nặng và khó cài.

## Quyết định

- Dùng **pypgx 0.27.0 public** làm star caller duy nhất.
- Chỉ nhận VCF **bgzip + index + fully phased**, không missing.
- **Không** cài Java/Beagle; VCF unphased bị từ chối trước khi chạy pypgx.
- Pin `pandas>=2.2,<3` (pypgx 0.27 lỗi với pandas 3).

## Hệ quả

- Đầu vào rõ ràng, pipeline nhẹ, không phụ thuộc Java.
- Không hỗ trợ VCF unphased; người dùng phải phase trước.
- Kết quả có thể khác bảng/fork VN; phải ghi rõ “public data / not clinical”.
- Nâng pypgx/pandas phải chạy lại test panel và cập nhật tài liệu.

## Phương án đã cân nhắc

| Phương án | Lý do không chọn |
|---|---|
| VN fork | Không public, không tái lập được; khác mục tiêu dùng public |
| Tự viết caller | Rủi ro sai allele, mất thời gian; pypgx đã được kiểm chứng rộng hơn |
| Tự phase bằng Beagle | Cần Java + panel 1KGP; tăng độ phức tạp MVP |

## Tham chiếu

- pypgx: <https://pypgx.readthedocs.io/>
- PyPI 0.27.0: <https://pypi.org/project/pypgx/0.27.0/>
- VCF spec: <https://samtools.github.io/hts-specs/VCFv4.3.pdf>
