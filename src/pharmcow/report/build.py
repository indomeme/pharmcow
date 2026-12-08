from __future__ import annotations

from dataclasses import asdict
from datetime import UTC, datetime
from importlib.metadata import PackageNotFoundError, version

from pharmcow.catalogs.panels import Panel
from pharmcow.schemas import DrugRecommendation, StarCall


def _version(package: str) -> str:
    try:
        return version(package)
    except PackageNotFoundError:
        return "unknown"


def build_report_data(
    panel: Panel,
    sample_id: str,
    calls: list[StarCall],
    recommendations: list[DrugRecommendation],
    *,
    assembly: str,
    gene_errors: dict[str, str] | None = None,
) -> dict:
    """Build the canonical report dict shared by HTML and PDF."""
    return {
        "schema_version": "1.0",
        "generated_at": datetime.now(UTC).isoformat(),
        "panel": {
            "id": panel.id,
            "name": panel.name,
            "source_version": panel.source_version,
        },
        "sample": {"id": sample_id},
        "assembly": assembly,
        "genes": [asdict(call) for call in calls],
        "drugs": [asdict(recommendation) for recommendation in recommendations],
        "gene_errors": gene_errors or {},
        "versions": {
            "pypgx": _version("pypgx"),
            "pandas": _version("pandas"),
            "panel_catalog": "2026-11-05",
        },
        "disclaimer": "Research/educational use only. Not for clinical use.",
        "limitations": [
            "HLA and CNV/SV are out of scope.",
            "Results depend on public pypgx/CPIC data.",
            "Indeterminate genes are not normal.",
            "This report does not replace clinical judgement.",
        ],
    }
