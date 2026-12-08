from __future__ import annotations

import csv
import zipfile
from pathlib import Path

from pharmcow.errors import PharmcowError
from pharmcow.schemas import StarCall


def parse_results_zip(results_zip: Path, gene: str) -> list[StarCall]:
    """Convert pypgx results.zip/data.tsv into canonical StarCall rows."""
    try:
        with zipfile.ZipFile(results_zip) as archive:
            members = [name for name in archive.namelist() if name.endswith("data.tsv")]
            if not members:
                raise PharmcowError(
                    "TOOL_FAILED",
                    f"results.zip has no data.tsv for {gene}.",
                )
            text = archive.read(members[0]).decode("utf-8")
    except zipfile.BadZipFile as exc:
        raise PharmcowError("TOOL_FAILED", f"Invalid results.zip for {gene}.") from exc

    lines = [line for line in text.splitlines() if line.strip()]
    if not lines:
        raise PharmcowError("TOOL_FAILED", f"Empty data.tsv for {gene}.")

    header = lines[0].split("\t")
    try:
        genotype_index = header.index("Genotype")
        phenotype_index = header.index("Phenotype")
    except ValueError as exc:
        raise PharmcowError(
            "TOOL_FAILED",
            f"data.tsv for {gene} is missing Genotype/Phenotype columns.",
        ) from exc

    calls: list[StarCall] = []
    for line in lines[1:]:
        fields = line.split("\t")
        if len(fields) <= max(genotype_index, phenotype_index):
            continue
        sample_id = fields[0].strip()
        if not sample_id:
            continue
        diplotype = fields[genotype_index].strip()
        phenotype = fields[phenotype_index].strip() or "Indeterminate"
        callable_ = bool(diplotype and diplotype.lower() not in {"none", "nan", "."})
        if not callable_:
            diplotype = ""
            phenotype = "Indeterminate"
        calls.append(
            StarCall(
                sample_id=sample_id,
                gene=gene,
                diplotype=diplotype,
                phenotype=phenotype,
                callable=callable_,
            )
        )

    if not calls:
        raise PharmcowError("TOOL_FAILED", f"No sample rows parsed for {gene}.")
    return calls


def write_star_csv(path: Path, calls: list[StarCall]) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["sample_id", "gene", "diplotype", "phenotype", "callable"])
        for call in calls:
            writer.writerow(
                [
                    call.sample_id,
                    call.gene,
                    call.diplotype,
                    call.phenotype,
                    str(call.callable).lower(),
                ]
            )
    return path


def parse_to_csv(results_zip: Path, gene: str, destination: Path) -> list[StarCall]:
    calls = parse_results_zip(results_zip, gene)
    write_star_csv(destination, calls)
    return calls
