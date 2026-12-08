from __future__ import annotations

import shutil
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated
from uuid import uuid4

from fastapi import FastAPI, File, Form, HTTPException, UploadFile

from pharmcow import __version__
from pharmcow.catalogs.panels import load_panel
from pharmcow.db import SessionLocal, init_db
from pharmcow.errors import PharmcowError
from pharmcow.models import Run, Sample, utcnow
from pharmcow.settings import settings
from pharmcow.star.qc import validate_vcf


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    init_db()
    yield


app = FastAPI(
    title="PharmCOW",
    version=__version__,
    lifespan=lifespan,
)


def _as_http(exc: PharmcowError) -> HTTPException:
    return HTTPException(
        status_code=exc.http_status,
        detail={"code": exc.code, "message": exc.message},
    )


def _save_upload(upload: UploadFile, destination: Path) -> None:
    upload.file.seek(0)
    with destination.open("wb") as handle:
        shutil.copyfileobj(upload.file, handle)


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok"}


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

    return {
        "run_id": run_id,
        "status": "queued",
        "panel": panel.id,
        "assembly": result.assembly,
    }
