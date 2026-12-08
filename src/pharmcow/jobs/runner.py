from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
from pathlib import Path
from uuid import uuid4

from sqlalchemy import select

from pharmcow.catalogs.panels import load_panel
from pharmcow.db import SessionLocal
from pharmcow.errors import PharmcowError
from pharmcow.models import Report, Run, Sample, utcnow
from pharmcow.recommend.engine import build_recommendations
from pharmcow.report.build import build_report_data
from pharmcow.report.render import render_report
from pharmcow.settings import settings
from pharmcow.star.panel_runner import run_panel

_EXECUTOR = ThreadPoolExecutor(
    max_workers=settings.max_workers,
    thread_name_prefix="pharmcow",
)


def submit_run(run_id: str) -> None:
    _EXECUTOR.submit(process_run, run_id)


def reset_stale_runs() -> None:
    """Fail runs that were interrupted by a process restart."""
    with SessionLocal() as db:
        runs = db.scalars(select(Run).where(Run.status.in_({"queued", "running"}))).all()
        for run in runs:
            run.status = "failed"
            run.error_code = "WORKER_RESTARTED"
            run.error_message = "The server restarted before this run finished."
            run.finished_at = utcnow()
        db.commit()


def _fail(run_id: str, code: str, message: str) -> None:
    with SessionLocal() as db:
        run = db.get(Run, run_id)
        if run is None:
            return
        run.status = "failed"
        run.error_code = code
        run.error_message = message
        run.finished_at = utcnow()
        db.commit()


def process_run(run_id: str) -> None:
    with SessionLocal() as db:
        run = db.get(Run, run_id)
        if run is None or run.status in {"done", "failed"}:
            return
        samples = db.scalars(select(Sample).where(Sample.run_id == run_id)).all()
        panel = load_panel(run.panel_id)
        params = run.params or {}
        assembly = params.get("assembly", "GRCh38")
        run.status = "running"
        run.stage = "star"
        run.started_at = utcnow()
        db.commit()
        sample_ids = [(sample.id, sample.barcode) for sample in samples]

    try:
        run_dir = Path(settings.data_dir) / "runs" / run_id
        result = run_panel(
            panel,
            Path(settings.uploads_dir) / run_id / "input.vcf.gz",
            run_dir / "star",
            tuple(barcode for _, barcode in sample_ids),
            assembly=assembly,
        )

        with SessionLocal() as db:
            run = db.get(Run, run_id)
            if run is not None:
                run.stage = "recommend"
                db.commit()

        report_dir = Path(settings.reports_dir) / run_id
        rendered = []
        for _, barcode in sample_ids:
            calls = [call for call in result.calls if call.sample_id == barcode]
            recommendations = build_recommendations(panel, calls, barcode)
            data = build_report_data(
                panel,
                barcode,
                calls,
                recommendations,
                assembly=assembly,
                gene_errors=result.errors,
            )
            html_path, pdf_path = render_report(data, report_dir, barcode)
            rendered.append((barcode, calls, data, html_path, pdf_path))

        with SessionLocal() as db:
            run = db.get(Run, run_id)
            if run is None:
                return
            run.stage = "report"
            for barcode, calls, data, html_path, pdf_path in rendered:
                sample = db.scalar(
                    select(Sample).where(Sample.run_id == run_id, Sample.barcode == barcode)
                )
                if sample is None:
                    continue
                sample.star = [asdict(call) for call in calls]
                db.add(
                    Report(
                        id=uuid4().hex,
                        run_id=run_id,
                        sample_id=sample.id,
                        html_path=str(html_path),
                        pdf_path=str(pdf_path),
                        data=data,
                    )
                )
            run.status = "done"
            run.stage = "done"
            run.finished_at = utcnow()
            db.commit()

    except PharmcowError as exc:
        _fail(run_id, exc.code, exc.message)
    except Exception as exc:
        _fail(run_id, "TOOL_FAILED", str(exc))
