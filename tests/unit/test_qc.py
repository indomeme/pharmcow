from pathlib import Path

import pytest

from pharmcow.catalogs.panels import load_panel
from pharmcow.errors import PharmcowError
from pharmcow.star.qc import validate_vcf
from tests.helpers import write_vcf


def _validate(path: Path, **kwargs):
    return validate_vcf(path, load_panel("antidepressants"), **kwargs)


def _assert_code(path: Path, code: str, **kwargs) -> None:
    with pytest.raises(PharmcowError) as exc:
        _validate(path, **kwargs)
    assert exc.value.code == code


def test_phased_vcf_passes(tmp_path: Path) -> None:
    path = write_vcf(tmp_path / "phased.vcf.gz")

    result = _validate(path)

    assert result.assembly == "GRCh38"
    assert result.samples == ("S1",)


def test_unphased_vcf_is_rejected(tmp_path: Path) -> None:
    path = write_vcf(tmp_path / "unphased.vcf.gz", genotypes=("0/1",))

    _assert_code(path, "INPUT_UNPHASED")


def test_missing_genotype_is_rejected(tmp_path: Path) -> None:
    path = write_vcf(tmp_path / "missing.vcf.gz", genotypes=("./.",))

    _assert_code(path, "INPUT_MISSING")


def test_plain_gzip_without_index_is_rejected(tmp_path: Path) -> None:
    path = write_vcf(tmp_path / "no-index.vcf.gz", bgzip=False, index=False)

    _assert_code(path, "INPUT_NO_INDEX")


def test_empty_vcf_is_rejected(tmp_path: Path) -> None:
    path = write_vcf(tmp_path / "empty.vcf.gz", empty=True)

    _assert_code(path, "INPUT_EMPTY")


def test_too_many_samples_are_rejected(tmp_path: Path) -> None:
    samples = tuple(f"S{i}" for i in range(97))
    path = write_vcf(
        tmp_path / "too-many.vcf.gz",
        genotypes=("0|1",) * len(samples),
        samples=samples,
    )

    _assert_code(path, "INPUT_TOO_MANY_SAMPLES")


def test_ncbi38_reference_is_detected(tmp_path: Path) -> None:
    path = write_vcf(
        tmp_path / "ncbi38.vcf.gz",
        reference="NCBI38",
        include_chr1=False,
    )

    result = _validate(path)

    assert result.assembly == "GRCh38"


def test_unknown_assembly_is_rejected(tmp_path: Path) -> None:
    path = write_vcf(
        tmp_path / "unknown.vcf.gz",
        reference=None,
        include_chr1=False,
    )

    _assert_code(path, "ASSEMBLY_UNKNOWN")
