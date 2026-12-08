from __future__ import annotations

import shutil
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated
from uuid import uuid4

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import select

from pharmcow import __version__
from pharmcow.catalogs.panels import list_panels, load_panel
from pharmcow.db import SessionLocal, init_db
from pharmcow.errors import PharmcowError
from pharmcow.jobs.runner import reset_stale_runs, submit_run
from pharmcow.models import Report, Run, Sample, utcnow
from pharmcow.settings import settings
from pharmcow.star.qc import validate_vcf

_API_DIR = Path(__file__).parent
_TEMPLATES = Jinja2Templates(directory=str(_API_DIR / "templates"))
_STAGES = [
    ("qc", "QC"),
    ("star", "Star calling"),
    ("recommend", "CPIC"),
    ("report", "Report"),
]
_STAGE_KEYS = [key for key, _ in _STAGES]


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    init_db()
    reset_stale_runs()
    yield


app = FastAPI(
    title="PharmCOW",
    version=__version__,
    lifespan=lifespan,
)
app.mount("/static", StaticFiles(directory=str(_API_DIR / "static")), name="static")


def _as_http(exc: PharmcowError) -> HTTPException:
    return HTTPException(
        status_code=exc.http_status,
        detail={"code": exc.code, "message": exc.message},
    )


def _save_upload(upload: UploadFile, destination: Path) -> None:
    upload.file.seek(0)
    with destination.open("wb") as handle:
        shutil.copyfileobj(upload.file, handle)


def _stage_index(stage: str) -> int:
    try:
        return _STAGE_KEYS.index(stage)
    except ValueError:
        return 0


def _run_context(db, run: Run) -> dict:
    samples = db.scalars(
        select(Sample).where(Sample.run_id == run.id).order_by(Sample.barcode)
    ).all()
    reports = {
        report.sample_id: report
        for report in db.scalars(select(Report).where(Report.run_id == run.id)).all()
    }
    return {
        "run": run,
        "samples": samples,
        "reports": reports,
        "stages": _STAGES,
        "stage_index": len(_STAGES) if run.status == "done" else _stage_index(run.stage),
    }


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/")
def index(request: Request):
    with SessionLocal() as db:
        runs = db.scalars(select(Run).order_by(Run.created_at.desc()).limit(20)).all()
    return _TEMPLATES.TemplateResponse(
        request,
        "index.html",
        {"runs": runs, "panels": list_panels(), "version": __version__},
    )


@app.get("/runs/{run_id}")
def run_page(request: Request, run_id: str):
    with SessionLocal() as db:
        run = db.get(Run, run_id)
        if run is None:
            raise HTTPException(status_code=404, detail="Run not found")
        context = _run_context(db, run)
    return _TEMPLATES.TemplateResponse(request, "run.html", context)


@app.get("/runs/{run_id}/status-fragment")
def run_status_fragment(request: Request, run_id: str):
    with SessionLocal() as db:
        run = db.get(Run, run_id)
        if run is None:
            raise HTTPException(status_code=404, detail="Run not found")
        context = _run_context(db, run)
    return _TEMPLATES.TemplateResponse(request, "_status.html", context)


@app.get("/runs/{run_id}/status")
def run_status(run_id: str) -> dict:
    with SessionLocal() as db:
        run = db.get(Run, run_id)
        if run is None:
            raise HTTPException(status_code=404, detail="Run not found")
        samples = db.scalars(
            select(Sample).where(Sample.run_id == run_id).order_by(Sample.barcode)
        ).all()
        reports = {
            report.sample_id: report
            for report in db.scalars(select(Report).where(Report.run_id == run_id)).all()
        }
    return {
        "id": run.id,
        "panel_id": run.panel_id,
        "status": run.status,
        "stage": run.stage,
        "error_code": run.error_code,
        "error_message": run.error_message,
        "samples": [
            {
                "id": sample.id,
                "barcode": sample.barcode,
                "report_ready": sample.id in reports,
                "report_url": (
                    f"/runs/{run_id}/samples/{sample.id}/report" if sample.id in reports else None
                ),
                "pdf_url": (
                    f"/runs/{run_id}/samples/{sample.id}/report.pdf"
                    if sample.id in reports and reports[sample.id].pdf_path
                    else None
                ),
            }
            for sample in samples
        ],
    }


def _report_paths(run_id: str, sample_id: str) -> tuple[Path, Path | None]:
    with SessionLocal() as db:
        report = db.scalar(
            select(Report).where(
                Report.run_id == run_id,
                Report.sample_id == sample_id,
            )
        )
        if report is None:
            raise HTTPException(status_code=404, detail="Report not ready")
        html_path = Path(report.html_path)
        pdf_path = Path(report.pdf_path) if report.pdf_path else None
    if not html_path.exists():
        raise HTTPException(status_code=404, detail="Report file missing")
    return html_path, pdf_path


@app.get("/runs/{run_id}/samples/{sample_id}/report")
def report_html(run_id: str, sample_id: str):
    html_path, _ = _report_paths(run_id, sample_id)
    return FileResponse(html_path, media_type="text/html")


@app.get("/runs/{run_id}/samples/{sample_id}/report.pdf")
def report_pdf(run_id: str, sample_id: str):
    _, pdf_path = _report_paths(run_id, sample_id)
    if pdf_path is None or not pdf_path.exists():
        raise HTTPException(status_code=404, detail="PDF not ready")
    return FileResponse(pdf_path, media_type="application/pdf", filename=pdf_path.name)


@app.post("/runs", status_code=202)
def create_run(
    vcf: Annotated[UploadFile, File(description="bgzipped, phased VCF")],
    panel_id: Annotated[str, Form()] = "antidepressants",
    assembly: Annotated[str, Form()] = "auto",
    index: Annotated[UploadFile | None, File()] = None,
) -> dict[str, str]:
    if not vcf.filename or not vcf.filename.endswith(".vcf.gz"):
        raise _as_http(PharmcowError("INPUT_INVALID_VCF", "Upload a .vcf.gz file."))
    if assembly not in {"auto", "GRCh37", "GRCh38"}:
        raise _as_http(PharmcowError("ASSEMBLY_UNKNOWN", "Assembly must be GRCh37 or GRCh38."))

    try:
        panel = load_panel(panel_id)
    except PharmcowError as exc:
        raise _as_http(exc) from exc

    run_id = uuid4().hex
    run_dir = settings.uploads_dir / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    vcf_path = run_dir / "input.vcf.gz"
    _save_upload(vcf, vcf_path)

    index_path: Path | None = None
    if index is not None and index.filename:
        suffix = Path(index.filename).suffix.lower()
        if suffix not in {".tbi", ".csi"}:
            raise _as_http(PharmcowError("INPUT_NO_INDEX", "Index must be .tbi or .csi."))
        index_path = Path(f"{vcf_path}{suffix}")
        _save_upload(index, index_path)

    params = {"filename": vcf.filename, "assembly": assembly, "panel_id": panel.id}
    with SessionLocal() as db:
        db.add(Run(id=run_id, panel_id=panel.id, status="running", stage="qc", params=params))
        db.commit()

    try:
        result = validate_vcf(
            vcf_path,
            panel,
            assembly=assembly,
            explicit_index=index_path,
        )
    except PharmcowError as exc:
        with SessionLocal() as db:
            run = db.get(Run, run_id)
            if run is not None:
                run.status = "failed"
                run.error_code = exc.code
                run.error_message = exc.message
                run.finished_at = utcnow()
                db.commit()
        raise _as_http(exc) from exc

    with SessionLocal() as db:
        run = db.get(Run, run_id)
        if run is None:
            raise HTTPException(status_code=500, detail="Run disappeared during QC")
        run.status = "queued"
        run.stage = "qc"
        run.params = {
            **params,
            "assembly": result.assembly,
            "sample_count": len(result.samples),
        }
        for barcode in result.samples:
            db.add(Sample(id=uuid4().hex, run_id=run_id, barcode=barcode, star=[]))
        db.commit()

    submit_run(run_id)
    return {
        "run_id": run_id,
        "status": "queued",
        "panel": panel.id,
        "assembly": result.assembly,
    }
