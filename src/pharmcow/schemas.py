from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class StarCall:
    sample_id: str
    gene: str
    diplotype: str
    phenotype: str
    callable: bool


@dataclass(frozen=True)
class DrugRecommendation:
    drug: str
    drug_class: str
    genes: tuple[str, ...]
    phenotypes: dict[str, str]
    status: str
    recommendation: str | None
    cpic_level: str | None
    guideline_url: str | None
    pmid: str | None
