from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class StarCall:
    sample_id: str
    gene: str
    diplotype: str
    phenotype: str
    callable: bool
