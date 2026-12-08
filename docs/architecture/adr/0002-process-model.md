# ADR-0002: In-process worker and SQLite

- **Trạng thái:** Accepted
- **Ngày:** 2026-11-05
- **Liên quan:** [overview](../overview.md), [database contract](../../contracts/database.md)

## Bối cảnh

MVP là app local, single-user, chạy panel 12 dược chất / 2 gene. Một run dự kiến dưới 1 phút. Cần xử lý nền để request upload không bị block, nhưng không muốn vận hành Redis/Celery/worker service.

## Quyết định

- Một process FastAPI duy nhất.
- Background job dùng `ThreadPoolExecutor(max_workers=1)`.
- Trạng thái job lưu trong SQLite (`runs.status`, `runs.stage`).
- API chỉ tạo `Run(queued)` và trả về ngay; UI poll `/runs/{id}/status`.
- Khi app khởi động, `reset_stale_runs()` đánh dấu các run `running` còn sót là `failed` với `WORKER_RESTARTED`.

## Hệ quả

- Đơn giản, không cần service ngoài; phù hợp máy cá nhân.
- Restart app sẽ làm mất job đang chạy; người dùng phải chạy lại.
- Không scale ngang; nếu cần nhiều instance phải chuyển sang queue bền vững (Postgres `SKIP LOCKED`, Redis, hoặc worker riêng).
- `max_workers=1` tránh tranh chấp CPU/RAM khi pypgx chạy subprocess.

## Phương án đã cân nhắc

| Phương án | Lý do không chọn |
|---|---|
| Celery + Redis | Thêm service, cấu hình, vận hành; quá mức cho MVP local |
| Chạy đồng bộ trong request | Upload/star calling lâu, dễ timeout |
| Worker process riêng | Tốt cho scale nhưng tăng độ phức tạp triển khai |

## Tham chiếu

- FastAPI background tasks: <https://fastapi.tiangolo.com/tutorial/background-tasks/>
- SQLite WAL: <https://www.sqlite.org/wal.html>
