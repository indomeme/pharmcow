# Kiến trúc MVP — PharmCOW

- **Trạng thái:** Draft v0.1 (F002)
- **Liên quan:** [PLAN](../PLAN.md), [PRD](../product/prd.md), [panel catalog](../contracts/panel-catalog.md)
- **Phạm vi:** panel `antidepressants` (12 dược chất, `CYP2D6` + `CYP2C19`)

Mục tiêu của tài liệu: chốt **cấu trúc codebase tối thiểu** đủ để implement MVP, không over-engineer.

## 0. Trạng thái triển khai

- **F003 đã xong:** scaffold `src/pharmcow/`, SQLite models, `GET /healthz`, test DB/health.
- **F004 đã xong:** panel catalog, `POST /runs`, upload VCF/index, QC gate.
- **F005 đã xong:** pypgx adapter 1 gene + parser `results.zip` → `star.csv`.
- **F006 đã xong:** panel runner 2 gene, gộp `star.csv`, gene fail → `callable=false`.
- **F007 đã xong:** CPIC mapping 12 dược chất, CPIC level/guideline, `not_evaluated` khi thiếu gene.
- **F008 đã xong:** report JSON → HTML + PDF A4 (2 trang với dữ liệu mẫu).
- **F009 đã xong:** job runner end-to-end, status/report API, htmx UI upload/status/report.
- **F010 đã xong:** Docker image + Postgres switch verified.
- **Chưa có:** demo rehearsal/thesis evidence (F012).
- Môi trường: pixi, Python 3.12.16.
- `./init.sh` hiện chạy `pixi install` + `pixi run check` (29 test).

---

## 1. Luồng chính

```
Browser (htmx)
  │  upload VCF + chọn panel
  ▼
FastAPI (api/app.py)
  │  tạo Run(status=queued), lưu file
  ▼
Job runner (jobs/runner.py)  ── background thread ──┐
  │                                                │
  ├─ 1. QC        (star/qc.py)                     │
  ├─ 2. pypgx     (star/pypgx_runner.py)           │
  ├─ 3. parse     (star/parse.py)                  │
  ├─ 4. CPIC      (recommend/engine.py)            │
  └─ 5. report    (report/build.py + render.py)    │
                                                   ▼
                                   SQLite (Run/Sample/Report)
                                   data/uploads, data/runs, data/reports
```

UI đọc trạng thái bằng htmx polling (`/runs/{id}/status`), không cần WebSocket/Redis.

---

## 2. Cấu trúc thư mục

```
PharmCOW/
├── pixi.toml
├── pixi.lock
├── ruff.toml                  # (F003) lint/format config
├── pytest.ini                 # (F003) testpaths
├── Dockerfile                 # (F010)
├── .env.example
├── AGENTS.md
├── feature_list.json
├── progress.md
├── session-handoff.md
├── init.sh
├── docs/
│   ├── PLAN.md
│   ├── product/prd.md
│   ├── domain/{pgx,vcf-input}.md
│   ├── contracts/panel-catalog.md
│   └── architecture/overview.md
├── src/pharmcow/
│   ├── __init__.py            # version
│   ├── settings.py            # PHARMCOW_* env
│   ├── errors.py              # error code + message
│   ├── schemas.py             # dataclass/pydantic dùng chung
│   ├── db.py                  # engine, session, init_db
│   ├── models.py              # Run, Sample, Report
│   ├── catalogs/
│   │   └── panels.csv         # panel + drug + genes (versioned)
│   ├── api/
│   │   ├── app.py             # FastAPI app + routes
│   │   ├── templates/
│   │   │   ├── base.html
│   │   │   ├── index.html
│   │   │   ├── run.html
│   │   │   ├── _status.html
│   │   │   └── report_view.html
│   │   └── static/
│   │       ├── app.css
│   │       ├── app.js
│   │       └── htmx.min.js
│   ├── jobs/
│   │   └── runner.py          # orchestrator, ThreadPoolExecutor
│   ├── star/
│   │   ├── qc.py              # index/assembly/phasing/missing
│   │   ├── pypgx_runner.py    # subprocess pypgx theo gene
│   │   └── parse.py           # results.zip -> star.csv
│   ├── recommend/
│   │   └── engine.py          # phenotype -> CPIC, lọc theo panel
│   ├── report/
│   │   ├── build.py           # report data JSON
│   │   ├── render.py          # HTML + PDF (WeasyPrint)
│   │   ├── templates/report.html
│   │   └── static/report.css
│   └── cli.py                 # serve / selftest
├── tests/
│   ├── conftest.py
│   ├── unit/
│   │   ├── test_qc.py
│   │   ├── test_parse.py
│   │   ├── test_recommend.py
│   │   └── test_report.py
│   ├── integration/
│   │   ├── test_api.py
│   │   └── test_job.py
│   └── fixtures/
│       ├── phased.vcf.gz
│       ├── unphased.vcf.gz
│       ├── missing.vcf.gz
│       └── expected/star.csv
└── data/                      # runtime, gitignored
    ├── pharmcow.db
    ├── uploads/{run_id}/
    ├── runs/{run_id}/
    └── reports/{run_id}/
```

Không có `pyproject.toml` ở MVP: `pixi.toml` quản lý env/task, `PYTHONPATH=src` để import, `ruff.toml`/`pytest.ini` cho tool. Khi cần package/CLI cài đặt chuẩn mới thêm `pyproject.toml`.

---

## 3. Trách nhiệm module

| Module | Làm gì | Không làm gì |
|---|---|---|
| `api/app.py` | HTTP, upload, render template, gọi job | Không gọi pypgx trực tiếp |
| `jobs/runner.py` | Orchestrate 5 bước, cập nhật status | Không chứa logic CPIC/report |
| `star/qc.py` | Kiểm tra VCF trước khi chạy | Không sửa VCF |
| `star/pypgx_runner.py` | Chạy pypgx cho gene panel | Không parse report |
| `star/parse.py` | `results.zip` → `star.csv`/dict | Không tra CPIC |
| `recommend/engine.py` | Map phenotype → recommendation, lọc panel | Không đọc/ghi HTTP |
| `report/build.py` | Tạo report data JSON | Không render HTML |
| `report/render.py` | HTML/PDF từ report data | Không query DB |
| `catalogs/panels.csv` | Nguồn panel/dược chất/gene | Không chứa logic |
| `db.py`/`models.py` | Persistence | Không chứa business logic |

## 4. Quy tắc phụ thuộc

```
api ──► jobs ──► star, recommend, report, db
report ──► schemas
recommend ──► schemas (và bảng pypgx)
star ──► qc/pypgx
```

- Không import ngược `star`/`recommend`/`report` vào `api`.
- `star`, `recommend`, `report` là pure-ish: nhận input, trả output; không mở DB/HTTP.
- `jobs` là nơi duy nhất cập nhật trạng thái DB trong pipeline.

## 5. Dữ liệu và lưu trữ

```
data/
├── pharmcow.db
├── uploads/{run_id}/input.vcf.gz
├── runs/{run_id}/
│   ├── star/{gene}.zip
│   ├── star.csv
│   └── logs/{gene}.log
└── reports/{run_id}/
    ├── {sample_id}.html
    └── {sample_id}.pdf
```

- File VCF/PDF/HTML không lưu trong DB; DB chỉ lưu metadata + JSON.
- `data/` bị gitignore.
- Postgres chỉ thay DB; file vẫn local (MVP single-host).

## 6. API tối thiểu

| Method | Path | Mục đích |
|---|---|---|
| GET | `/healthz` | health check |
| GET | `/` | upload + danh sách run |
| POST | `/runs` | multipart: `vcf`, `tbi?`, `panel_id` |
| GET | `/runs/{run_id}` | trang run |
| GET | `/runs/{run_id}/status` | htmx fragment trạng thái |
| GET | `/runs/{run_id}/samples/{sample_id}/report` | HTML report |
| GET | `/runs/{run_id}/samples/{sample_id}/report.pdf` | PDF |
| GET | `/runs/{run_id}/samples/{sample_id}/star.csv` | dữ liệu trung gian (should) |

## 7. DB schema tối thiểu

```text
runs
  id            TEXT PK
  panel_id      TEXT
  status        TEXT  queued|running|done|failed
  stage         TEXT  qc|star|recommend|report
  error_code    TEXT NULL
  params_json   TEXT/JSON
  created_at    TIMESTAMP
  finished_at   TIMESTAMP NULL

samples
  id            TEXT PK
  run_id        TEXT FK -> runs.id
  barcode       TEXT
  star_json     TEXT/JSON
  created_at    TIMESTAMP

reports
  id            TEXT PK
  run_id        TEXT FK
  sample_id     TEXT FK
  html_path     TEXT
  pdf_path      TEXT NULL
  data_json     TEXT/JSON
  created_at    TIMESTAMP
```

- SQLite mặc định; Postgres dùng cùng schema (JSONB).
- `create_all()` cho MVP; Alembic khi schema bắt đầu thay đổi.

## 8. Cấu hình

| Env | Mặc định | Ý nghĩa |
|---|---|---|
| `PHARMCOW_DATA_DIR` | `./data` | uploads/runs/reports/db |
| `PHARMCOW_DATABASE_URL` | SQLite `data/pharmcow.db` | Postgres nếu set |
| `PHARMCOW_PANEL` | `antidepressants` | panel mặc định |
| `PHARMCOW_MAX_WORKERS` | `1` | số job chạy song song |
| `PHARMCOW_PYPGX_THREADS` | `4` | thread pypgx |
| `PHARMCOW_HOST` / `PORT` | `127.0.0.1` / `8000` | server |

## 9. Testing

- `tests/unit`: QC (phased/missing/index), parse, recommend, report data.
- `tests/integration`: upload → job → report với fixture nhỏ.
- Fixtures VCF rất nhỏ, chỉ chứa variant của panel; không commit VCF lớn.
- `pixi run check` là cổng bắt buộc.

## 10. Không có trong MVP

- Redis/Celery, WebSocket, auth, multi-tenant.
- Repository/service layer, DI container.
- Alembic, S3, multi-instance.
- HLA/CNV/SV, toàn bộ 58 gene/59 dược chất.
- `pyproject.toml`/package publish (thêm sau nếu cần).

## 11. Hướng mở rộng

1. Thêm panel mới: chỉ sửa `catalogs/panels.csv` + test + docs.
2. Postgres: đổi `PHARMCOW_DATABASE_URL`; file local vẫn cần shared storage nếu scale.
3. Toàn bộ 58 gene/59 dược chất: feature `F011`, cần benchmark/report length.
4. Đóng gói: thêm `pyproject.toml` + entrypoint `pharmcow` nếu cần cài đặt.
