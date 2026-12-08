from pathlib import Path

from pharmcow.catalogs.panels import load_panel
from pharmcow.recommend.engine import build_recommendations
from pharmcow.report.build import build_report_data
from pharmcow.report.render import render_report
from pharmcow.schemas import StarCall


def _report_data():
    panel = load_panel("antidepressants")
    calls = [
        StarCall("S1", "CYP2C19", "*1/*1", "Normal Metabolizer", True),
        StarCall("S1", "CYP2D6", "*1/*4", "Intermediate Metabolizer", True),
    ]
    recommendations = build_recommendations(panel, calls, "S1")
    return build_report_data(
        panel,
        "S1",
        calls,
        recommendations,
        assembly="GRCh38",
    )


def test_build_report_data_contains_panel_and_drugs() -> None:
    data = _report_data()

    assert data["panel"]["id"] == "antidepressants"
    assert data["sample"]["id"] == "S1"
    assert data["assembly"] == "GRCh38"
    assert len(data["genes"]) == 2
    assert len(data["drugs"]) == 12
    assert "Not for clinical use" in data["disclaimer"]
    assert data["limitations"]


def test_render_report_writes_html_and_pdf(tmp_path: Path) -> None:
    html_path, pdf_path = render_report(_report_data(), tmp_path / "reports", "S1")

    assert html_path.exists()
    assert pdf_path.exists()
    html = html_path.read_text()
    assert "Pharmacogenomics Report" in html
    assert "citalopram" in html
    assert "Not for clinical use" in html
    assert "CPIC level" in html
    assert pdf_path.read_bytes().startswith(b"%PDF")
