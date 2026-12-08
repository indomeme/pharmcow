from __future__ import annotations

import pypgx

from pharmcow.catalogs.panels import Drug, Panel
from pharmcow.schemas import DrugRecommendation, StarCall


def _text(value: object) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    if not text or text.lower() in {"nan", "none"}:
        return None
    return text


def _metadata(cpic_table, drug: str, genes: tuple[str, ...]):
    subset = cpic_table[cpic_table["Drug"].str.lower() == drug.lower()]
    for gene in genes:
        rows = subset[subset["Gene"] == gene]
        if not rows.empty:
            row = rows.iloc[0]
            return (
                _text(row.get("CPICLevel")),
                _text(row.get("Guideline")),
                _text(row.get("PMID")),
            )
    if not subset.empty:
        row = subset.iloc[0]
        return (
            _text(row.get("CPICLevel")),
            _text(row.get("Guideline")),
            _text(row.get("PMID")),
        )
    return None, None, None


def _get_recommendation(drug: Drug, phenotypes: dict[str, str]) -> str | None:
    genes = drug.genes
    args: list[str] = [drug.name, genes[0], phenotypes[genes[0]]]
    if len(genes) > 1:
        args += [genes[1], phenotypes[genes[1]]]
    try:
        value = pypgx.get_recommendation(*args)
    except Exception:
        return None
    return _text(value)


def build_recommendations(
    panel: Panel,
    calls: list[StarCall],
    sample_id: str,
) -> list[DrugRecommendation]:
    """Map one sample's star calls to CPIC recommendations for panel drugs."""
    by_gene = {call.gene: call for call in calls if call.sample_id == sample_id}
    cpic_table = pypgx.load_cpic_table()
    results: list[DrugRecommendation] = []

    for drug in panel.drugs:
        phenotypes = {
            gene: (
                by_gene[gene].phenotype
                if gene in by_gene and by_gene[gene].callable
                else "Indeterminate"
            )
            for gene in drug.genes
        }
        cpic_level, guideline_url, pmid = _metadata(cpic_table, drug.name, drug.genes)

        evaluable = all(
            gene in by_gene
            and by_gene[gene].callable
            and by_gene[gene].phenotype != "Indeterminate"
            for gene in drug.genes
        )
        if not evaluable:
            results.append(
                DrugRecommendation(
                    drug=drug.name,
                    drug_class=drug.drug_class,
                    genes=drug.genes,
                    phenotypes=phenotypes,
                    status="not_evaluated",
                    recommendation=None,
                    cpic_level=cpic_level,
                    guideline_url=guideline_url,
                    pmid=pmid,
                )
            )
            continue

        recommendation = _get_recommendation(drug, phenotypes)
        status = "no_recommendation" if recommendation is None else "recommended"
        results.append(
            DrugRecommendation(
                drug=drug.name,
                drug_class=drug.drug_class,
                genes=drug.genes,
                phenotypes=phenotypes,
                status=status,
                recommendation=recommendation,
                cpic_level=cpic_level,
                guideline_url=guideline_url,
                pmid=pmid,
            )
        )

    return results
