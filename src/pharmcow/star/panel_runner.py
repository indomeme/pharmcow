from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from pharmcow.catalogs.panels import Panel
from pharmcow.errors import PharmcowError
from pharmcow.schemas import StarCall
from pharmcow.star.parse import parse_results_zip, write_star_csv
from pharmcow.star.pypgx_runner import run_pypgx


@dataclass(frozen=True)
class PanelRunResult:
    calls: list[StarCall]
    errors: dict[str, str]
    star_csv: Path


def _not_callable(sample_id: str, gene: str) -> StarCall:
    return StarCall(
        sample_id=sample_id,
        gene=gene,
        diplotype="",
        phenotype="Indeterminate",
        callable=False,
    )


def run_panel(
    panel: Panel,
    vcf_path: Path,
    work_dir: Path,
    samples: tuple[str, ...],
    *,
    assembly: str = "GRCh38",
) -> PanelRunResult:
    """Run pypgx for every panel gene and write one combined star.csv."""
    work_dir = Path(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)

    by_key: dict[tuple[str, str], StarCall] = {}
    errors: dict[str, str] = {}

    for gene in panel.genes:
        try:
            results = run_pypgx(gene, vcf_path, work_dir / gene, assembly=assembly)
            gene_calls = parse_results_zip(results, gene)
        except PharmcowError as exc:
            errors[gene] = f"{exc.code}: {exc.message}"
            for sample_id in samples:
                by_key[(sample_id, gene)] = _not_callable(sample_id, gene)
            continue

        by_sample = {call.sample_id: call for call in gene_calls}
        for sample_id in samples:
            by_key[(sample_id, gene)] = by_sample.get(
                sample_id,
                _not_callable(sample_id, gene),
            )

    ordered = [by_key[(sample_id, gene)] for sample_id in samples for gene in panel.genes]
    star_csv = write_star_csv(work_dir / "star.csv", ordered)
    return PanelRunResult(calls=ordered, errors=errors, star_csv=star_csv)
