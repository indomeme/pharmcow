from pathlib import Path

import pytest

from pharmcow.star.parse import parse_results_zip, parse_to_csv
from pharmcow.star.pypgx_runner import run_pypgx
from tests.helpers import write_cyp4f2_vcf


@pytest.mark.slow
def test_pypgx_adapter_and_parser(tmp_path: Path) -> None:
    vcf = write_cyp4f2_vcf(tmp_path / "cyp4f2.vcf.gz")

    results = run_pypgx("CYP4F2", vcf, tmp_path / "pipeline")
    calls = parse_results_zip(results, "CYP4F2")
    parse_to_csv(results, "CYP4F2", tmp_path / "star.csv")

    assert results.name == "results.zip"
    assert calls
    assert calls[0].sample_id == "A"
    assert calls[0].diplotype.startswith("*")
    assert (tmp_path / "star.csv").exists()
