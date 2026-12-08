import pytest

from pharmcow.catalogs.panels import list_panels, load_panel
from pharmcow.errors import PharmcowError


def test_load_antidepressants_panel() -> None:
    panel = load_panel("antidepressants")

    assert panel.id == "antidepressants"
    assert panel.source_version == "0.27.0"
    assert panel.genes == ("CYP2C19", "CYP2D6")
    assert len(panel.drugs) == 12
    assert {drug.drug_class for drug in panel.drugs} == {"SSRI", "TCA"}


def test_list_panels() -> None:
    assert list_panels() == ("antidepressants",)


def test_unknown_panel() -> None:
    with pytest.raises(PharmcowError) as exc:
        load_panel("nope")

    assert exc.value.code == "PANEL_UNKNOWN"
