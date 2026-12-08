# ADR-0003: Local files + SQLite, Postgres optional

- **Trạng thái:** Accepted
- **Ngày:** 2026-11-05
- **Liên quan:** [overview](../overview.md), [database contract](../../contracts/database.md)

## Bối cảnh

Cần lưu VCF, kết quả pypgx, HTML/PDF và metadata run. MVP chạy một máy; không muốn dựng S3/Mongo/Postgres ngay.

## Quyết định

- **SQLite** mặc định tại `data/pharmcow.db`, bật WAL + foreign keys + busy timeout.
- **Postgres optional** qua `PHARMCOW_DATABASE_URL`; cùng schema, JSON → JSONB.
- File lớn nằm trên filesystem:
  - `data/uploads/{run_id}/`
  - `data/runs/{run_id}/`
  - `data/reports/{run_id}/`
- DB chỉ lưu metadata + JSON + đường dẫn file, **không** lưu blob VCF/PDF.
- `data/` bị gitignore; không commit dữ liệu.

## Hệ quả

- Cài đặt đơn giản, backup bằng copy thư mục.
- Postgres chỉ giải quyết phần DB; nhiều instance vẫn cần **shared storage** (S3/volume) cho file.
- Xóa run phải xóa cả DB record và thư mục file tương ứng.
- Không có transactional consistency giữa DB và file; chấp nhận cho MVP, cần dọn rác định kỳ.

## Phương án đã cân nhắc

| Phương án | Lý do không chọn |
|---|---|
| Postgres + S3 ngay | Quá nhiều hạ tầng cho đồ án local |
| Lưu blob trong DB | DB phình, backup chậm, không cần |
| Mongo | Không cần document DB; SQLAlchemy đủ |

## Tham chiếu

- SQLite WAL: <https://www.sqlite.org/wal.html>
- SQLAlchemy: <https://docs.sqlalchemy.org/en/20/>
- psycopg 3: <https://www.psycopg.org/psycopg3/docs/>
