# Contract: database schema

- **Trạng thái:** Draft v1.0 (F002)
- **Liên quan:** [ADR-0002](../architecture/adr/0002-process-model.md), [ADR-0003](../architecture/adr/0003-storage.md)

## 1. Mục đích

Schema tối thiểu cho MVP, chạy SQLite mặc định và Postgres optional. DB chỉ lưu metadata/JSON/đường dẫn; file lớn nằm trong `data/`.

## 2. Bảng

### `runs`

| Cột | Kiểu | Ghi chú |
|---|---|---|
| `id` | `VARCHAR(32)` PK | UUID hex |
| `panel_id` | `VARCHAR(64)` | `antidepressants` |
| `status` | `VARCHAR(16)` | `queued`, `running`, `done`, `failed` |
| `stage` | `VARCHAR(16)` | `queued`, `qc`, `star`, `recommend`, `report`, `done` |
| `error_code` | `VARCHAR(64)` NULL | ví dụ `INPUT_UNPHASED` |
| `error_message` | `TEXT` NULL | thông báo cho người dùng |
| `params_json` | `JSON` | assembly, sample_count, client info |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | UTC |
| `started_at` | `TIMESTAMP WITH TIME ZONE` NULL | |
| `finished_at` | `TIMESTAMP WITH TIME ZONE` NULL | |

Index: `created_at` (list run mới nhất), `status` (nếu cần recover).

### `samples`

| Cột | Kiểu | Ghi chú |
|---|---|---|
| `id` | `VARCHAR(32)` PK | UUID hex |
| `run_id` | `VARCHAR(32)` FK → `runs.id` | `ON DELETE CASCADE` |
| `barcode` | `VARCHAR(128)` | sample name từ VCF |
| `star_json` | `JSON` | canonical gene records |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | UTC |

Index: `run_id`; unique `(run_id, barcode)`.

### `reports`

| Cột | Kiểu | Ghi chú |
|---|---|---|
| `id` | `VARCHAR(32)` PK | UUID hex |
| `run_id` | `VARCHAR(32)` FK → `runs.id` | `ON DELETE CASCADE` |
| `sample_id` | `VARCHAR(32)` FK → `samples.id` | `ON DELETE CASCADE` |
| `html_path` | `TEXT` | đường dẫn tương đối/tuyệt đối |
| `pdf_path` | `TEXT` NULL | null nếu PDF lỗi |
| `data_json` | `JSON` | report JSON canonical |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | UTC |

Index: `run_id`; unique `(run_id, sample_id)`.

## 3. Quan hệ

```text
runs 1 ─── n samples
runs 1 ─── n reports
samples 1 ─── 0..1 reports
```

## 4. Trạng thái

```text
queued ──► running ──► done
                └────► failed
```

- `stage` cập nhật tuần tự: `qc → star → recommend → report`.
- Khi `failed`, giữ `stage` cuối cùng để debug.
- Không cho `done` nếu chưa có ít nhất một report.

## 5. Khởi động lại

`reset_stale_runs()`:

- `running` → `failed`, `error_code=WORKER_RESTARTED`.
- `queued` → giữ nguyên hoặc fail; MVP chọn **fail** để tránh job treo.
- Không tự chạy lại; người dùng upload lại.

## 6. SQLite / Postgres

- SQLite: `PRAGMA journal_mode=WAL`, `foreign_keys=ON`, `busy_timeout=30000`.
- Postgres: dùng `JSONB` cho `params_json`, `star_json`, `data_json`.
- Timestamp UTC; hiển thị local ở UI.
- `create_all()` cho MVP; Alembic trước khi schema thay đổi production.
- `PHARMCOW_DATABASE_URL` đổi DB; file vẫn local.

## 7. Xóa dữ liệu

- Xóa run: xóa `reports`, `samples`, `runs` (cascade) + thư mục `data/uploads/{run_id}`, `data/runs/{run_id}`, `data/reports/{run_id}`.
- Không có soft delete trong MVP.

## 8. Validation

- `status`/`stage` thuộc enum.
- `barcode` không rỗng.
- `params_json`/`star_json`/`data_json` là JSON hợp lệ.
- `html_path` tồn tại khi `status=done` (kiểm tra ở job, không phải DB constraint).
