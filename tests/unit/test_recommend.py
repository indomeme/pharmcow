from pharmcow.catalogs.panels import load_panel
from pharmcow.recommend.engine import build_recommendations
from pharmcow.schemas import StarCall


def _calls(normal: bool = True) -> list[StarCall]:
    phenotype = "Normal Metabolizer" if normal else "Indeterminate"
    return [
        StarCall("S1", "CYP2C19", "*1/*1", phenotype, True),
        StarCall("S1", "CYP2D6", "*1/*1", phenotype, True),
    ]


def test_all_panel_drugs_are_evaluated() -> None:
    recommendations = build_recommendations(load_panel("antidepressants"), _calls(), "S1")

    assert len(recommendations) == 12
    assert {item.status for item in recommendations} == {"recommended"}
    assert all(item.recommendation for item in recommendations)
    assert all(item.cpic_level for item in recommendations)


def test_missing_gene_marks_dependent_drugs_not_evaluated() -> None:
    calls = [
        StarCall("S1", "CYP2C19", "*1/*1", "Normal Metabolizer", True),
        StarCall("S1", "CYP2D6", "", "Indeterminate", False),
    ]

    by_drug = {
        item.drug: item
        for item in build_recommendations(load_panel("antidepressants"), calls, "S1")
    }

    assert by_drug["citalopram"].status == "recommended"
    assert by_drug["amitriptyline"].status == "not_evaluated"
    assert by_drug["amitriptyline"].recommendation is None


def test_indeterminate_phenotype_is_not_evaluated() -> None:
    calls = [
        StarCall("S1", "CYP2C19", "*1/*1", "Normal Metabolizer", True),
        StarCall("S1", "CYP2D6", "*1/*1", "Indeterminate", True),
    ]

    by_drug = {
        item.drug: item
        for item in build_recommendations(load_panel("antidepressants"), calls, "S1")
    }

    assert by_drug["citalopram"].status == "recommended"
    assert by_drug["fluvoxamine"].status == "not_evaluated"


def test_no_recommendation_is_not_invented() -> None:
    calls = [
        StarCall("S1", "CYP2C19", "*1/*1", "Normal Metabolizer", True),
        StarCall("S1", "CYP2D6", "*1/*1", "Ultrarapid Metabolizer", True),
    ]

    by_drug = {
        item.drug: item
        for item in build_recommendations(load_panel("antidepressants"), calls, "S1")
    }

    assert by_drug["fluvoxamine"].status == "no_recommendation"
    assert by_drug["fluvoxamine"].recommendation is None
