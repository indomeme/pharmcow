import time
from pathlib import Path

import pytest

from pharmcow.catalogs.panels import load_panel
from pharmcow.errors import PharmcowError
from pharmcow.schemas import StarCall
from pharmcow.star import panel_runner
from pharmcow.star.panel_runner import run_panel
from tests.helpers import write_vcf


def test_run_panel_combines_genes_and_marks_failures(tmp_path: Path, monkeypatch) -> None:
    panel = load_panel("antidepressants")

    def fake_run(gene, vcf, output, assembly="GRCh38"):
        if gene == "CYP2D6":
            raise PharmcowError("TOOL_FAILED", "synthetic failure")
        return tmp_path / f"{gene}.zip"

    def fake_parse(results_zip, gene):
        return [
            StarCall("S1", gene, "*1/*1", "Normal Metabolizer", True),
            StarCall("S2", gene, "*1/*4", "Intermediate Metabolizer", True),
        ]

    monkeypatch.setattr(panel_runner, "run_pypgx", fake_run)
    monkeypatch.setattr(panel_runner, "parse_results_zip", fake_parse)

    result = run_panel(panel, tmp_path / "panel.vcf.gz", tmp_path / "star", ("S1", "S2"))

    assert result.star_csv.exists()
    assert result.errors == {"CYP2D6": "TOOL_FAILED: synthetic failure"}
    assert len(result.calls) == 4
    assert {call.gene for call in result.calls} == {"CYP2C19", "CYP2D6"}
    assert all(call.callable for call in result.calls if call.gene == "CYP2C19")
    assert all(not call.callable for call in result.calls if call.gene == "CYP2D6")


@pytest.mark.slow
def test_real_panel_run_for_two_genes(tmp_path: Path) -> None:
    panel = load_panel("antidepressants")
    vcf = write_vcf(tmp_path / "panel.vcf.gz")

    started = time.perf_counter()
    result = run_panel(panel, vcf, tmp_path / "star", ("S1",), assembly="GRCh38")
    elapsed = time.perf_counter() - started

    assert result.errors == {}
    assert result.star_csv.exists()
    assert len(result.calls) == len(panel.genes) == 2
    assert {call.gene for call in result.calls} == set(panel.genes)
    assert elapsed < 120
