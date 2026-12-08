from __future__ import annotations

import csv
from dataclasses import dataclass
from importlib.resources import files

from pharmcow.errors import PharmcowError


@dataclass(frozen=True)
class Drug:
    name: str
    drug_class: str
    genes: tuple[str, ...]


@dataclass(frozen=True)
class Panel:
    id: str
    name: str
    source_version: str
    drugs: tuple[Drug, ...]

    @property
    def genes(self) -> tuple[str, ...]:
        return tuple(sorted({gene for drug in self.drugs for gene in drug.genes}))


def _catalog_path():
    return files("pharmcow.catalogs").joinpath("panels.csv")


def load_panel(panel_id: str) -> Panel:
    path = _catalog_path()
    with path.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))

    selected = [
        row for row in rows if row["panel_id"] == panel_id and row["active"].lower() == "true"
    ]
    if not selected:
        raise PharmcowError("PANEL_UNKNOWN", f"Unknown panel: {panel_id}", http_status=422)

    drugs: list[Drug] = []
    seen: set[str] = set()
    source_versions = {row["source_version"] for row in selected}
    if len(source_versions) != 1:
        raise PharmcowError("PANEL_INVALID", f"Panel {panel_id} has inconsistent source versions")

    for row in selected:
        name = row["drug"].strip().lower()
        if not name or name in seen:
            raise PharmcowError("PANEL_INVALID", f"Duplicate or empty drug in panel {panel_id}")
        seen.add(name)
        genes = tuple(gene.strip().upper() for gene in row["genes"].split(";") if gene.strip())
        if not genes:
            raise PharmcowError("PANEL_INVALID", f"Drug {name} has no genes")
        drugs.append(Drug(name=name, drug_class=row["drug_class"].strip(), genes=genes))

    first = selected[0]
    return Panel(
        id=panel_id,
        name=first["panel_name"].strip(),
        source_version=first["source_version"],
        drugs=tuple(drugs),
    )


def list_panels() -> tuple[str, ...]:
    path = _catalog_path()
    with path.open("r", encoding="utf-8", newline="") as handle:
        rows = csv.DictReader(handle)
        return tuple(sorted({row["panel_id"] for row in rows if row["active"].lower() == "true"}))
