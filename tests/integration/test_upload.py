from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy import select

from pharmcow.api.app import app
from pharmcow.db import SessionLocal
from pharmcow.models import Run, Sample
from tests.helpers import write_vcf


def _client() -> TestClient:
    return TestClient(app)


def _upload(client: TestClient, path: Path, panel: str = "antidepressants"):
    return client.post(
        "/runs",
        data={"panel_id": panel},
        files={"vcf": (path.name, path.read_bytes(), "application/gzip")},
    )


def test_valid_upload_creates_queued_run(tmp_path: Path) -> None:
    path = write_vcf(tmp_path / "phased.vcf.gz")

    with _client() as client:
        response = _upload(client, path)

    assert response.status_code == 202
    body = response.json()
    assert body["panel"] == "antidepressants"
    assert body["assembly"] == "GRCh38"

    with SessionLocal() as db:
        run = db.get(Run, body["run_id"])
        samples = db.scalars(select(Sample).where(Sample.run_id == body["run_id"])).all()
    assert run is not None
    assert run.status == "queued"
    assert [sample.barcode for sample in samples] == ["S1"]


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
