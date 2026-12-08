import zipfile
from pathlib import Path

from pharmcow.star.parse import parse_results_zip, write_star_csv


def _zip_with_data(tmp_path: Path, data: str) -> Path:
    path = tmp_path / "results.zip"
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("tmp/data.tsv", data)
    return path


def test_parse_called_and_indeterminate_rows(tmp_path: Path) -> None:
    path = _zip_with_data(
        tmp_path,
        "\tGenotype\tPhenotype\tHaplotype1\n"
        "S1\t*1/*4\tIntermediate Metabolizer\t*1;\n"
        "S2\tNone\tIndeterminate\t;\n",
    )

    calls = parse_results_zip(path, "CYP2D6")

    assert [(call.sample_id, call.callable) for call in calls] == [("S1", True), ("S2", False)]
    assert calls[0].diplotype == "*1/*4"
    assert calls[0].phenotype == "Intermediate Metabolizer"
    assert calls[1].diplotype == ""
    assert calls[1].phenotype == "Indeterminate"


def test_write_star_csv(tmp_path: Path) -> None:
    path = _zip_with_data(
        tmp_path,
        "\tGenotype\tPhenotype\nS1\t*1/*2\tIndeterminate\n",
    )
    calls = parse_results_zip(path, "CYP4F2")
    output = write_star_csv(tmp_path / "star.csv", calls)

    assert output.read_text() == (
        "sample_id,gene,diplotype,phenotype,callable\nS1,CYP4F2,*1/*2,Indeterminate,true\n"
    )
