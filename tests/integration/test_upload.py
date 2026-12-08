import time
from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy import select

from pharmcow.api.app import app
from pharmcow.db import SessionLocal
from pharmcow.models import Report, Run, Sample
from tests.helpers import write_vcf


def _client() -> TestClient:
    return TestClient(app)


def _upload(client: TestClient, path: Path, panel: str = "antidepressants"):
    return client.post(
        "/runs",
        data={"panel_id": panel},
        files={"vcf": (path.name, path.read_bytes(), "application/gzip")},
    )


def _wait_for_run(run_id: str, timeout: float = 30) -> Run:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        with SessionLocal() as db:
            run = db.get(Run, run_id)
        if run is not None and run.status in {"done", "failed"}:
            return run
        time.sleep(0.2)
    raise AssertionError(f"run {run_id} did not finish in {timeout}s")


def test_valid_upload_completes_and_creates_report(tmp_path: Path) -> None:
    path = write_vcf(tmp_path / "phased.vcf.gz")

    with _client() as client:
        response = _upload(client, path)
        assert response.status_code == 202
        body = response.json()
        run = _wait_for_run(body["run_id"])
        status = client.get(f"/runs/{body['run_id']}/status")
        sample_id = status.json()["samples"][0]["id"]
        report = client.get(f"/runs/{body['run_id']}/samples/{sample_id}/report")
        pdf = client.get(f"/runs/{body['run_id']}/samples/{sample_id}/report.pdf")
        index = client.get("/")
        run_page = client.get(f"/runs/{body['run_id']}")
        fragment = client.get(f"/runs/{body['run_id']}/status-fragment")
        htmx = client.get("/static/htmx.min.js")

    assert body["panel"] == "antidepressants"
    assert body["assembly"] == "GRCh38"
    assert run.status == "done"
    assert status.status_code == 200
    assert status.json()["status"] == "done"
    assert report.status_code == 200
    assert "Pharmacogenomics Report" in report.text
    assert pdf.status_code == 200
    assert pdf.content.startswith(b"%PDF")
    assert index.status_code == 200
    assert "New run" in index.text
    assert "Drop VCF here" in index.text
    assert run_page.status_code == 200
    assert "Samples" in run_page.text
    assert fragment.status_code == 200
    assert "Samples" in fragment.text
    assert htmx.status_code == 200

    with SessionLocal() as db:
        samples = db.scalars(select(Sample).where(Sample.run_id == body["run_id"])).all()
        reports = db.scalars(select(Report).where(Report.run_id == body["run_id"])).all()
    assert [sample.barcode for sample in samples] == ["S1"]
    assert len(reports) == 1


def test_unphased_upload_returns_error_code(tmp_path: Path) -> None:
    path = write_vcf(tmp_path / "unphased.vcf.gz", genotypes=("0/1",))

    with _client() as client:
        response = _upload(client, path)

    assert response.status_code == 400
    assert response.json()["detail"]["code"] == "INPUT_UNPHASED"


def test_unknown_panel_is_rejected(tmp_path: Path) -> None:
    path = write_vcf(tmp_path / "phased.vcf.gz")

    with _client() as client:
        response = _upload(client, path, panel="nope")

    assert response.status_code == 422
    assert response.json()["detail"]["code"] == "PANEL_UNKNOWN"


def test_upload_accepts_index_file(tmp_path: Path) -> None:
    path = write_vcf(tmp_path / "phased.vcf.gz")
    index = Path(f"{path}.tbi")

    with _client() as client:
        response = client.post(
            "/runs",
            data={"panel_id": "antidepressants"},
            files={
                "vcf": (path.name, path.read_bytes(), "application/gzip"),
                "index": ("input.vcf.gz.tbi", index.read_bytes(), "application/octet-stream"),
            },
        )

    assert response.status_code == 202
    _wait_for_run(response.json()["run_id"])


def test_unknown_assembly_returns_error_code(tmp_path: Path) -> None:
    path = write_vcf(
        tmp_path / "unknown.vcf.gz",
        reference=None,
        include_chr1=False,
    )

    with _client() as client:
        response = _upload(client, path)

    assert response.status_code == 400
    assert response.json()["detail"]["code"] == "ASSEMBLY_UNKNOWN"
