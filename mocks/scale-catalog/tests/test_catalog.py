"""Unit tests for the Mock Scale Catalog."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from mock_scale_catalog import (
    DEFAULT_SCALES_DIR,
    MockScaleCatalog,
    ScaleDescriptor,
    get_scale,
    list_scales,
)

EXPECTED_SCALE_IDS = sorted(
    [
        "asa_physical_status_classification",
        "centor_mcisaac_score",
        "gdm_glucose_diagnosis",
        "hba1c_diagnosis_adults",
        "holliday_segar_maintenance_fluids",
        "kawasaki_disease_diagnosis",
        "resistant_hypertension_diagnosis",
    ]
)


def test_list_scales_loads_all_bundled_scales_without_logic() -> None:
    catalog = MockScaleCatalog()
    scales = catalog.list_scales()

    assert [s["metadata"]["id"] for s in scales] == EXPECTED_SCALE_IDS
    for scale in scales:
        assert "logic" not in scale
        assert "schema_version" in scale
        assert "metadata" in scale
        assert "pre_conditions" in scale
        assert "inputs" in scale
        assert "outputs" in scale
        assert len(scale["inputs"]) > 0
        assert len(scale["outputs"]) > 0


def test_get_scale_returns_single_scale_without_logic() -> None:
    catalog = MockScaleCatalog()
    centor = catalog.get_scale("centor_mcisaac_score")

    assert centor["metadata"]["id"] == "centor_mcisaac_score"
    assert centor["metadata"]["name"] == "Skala Centora / McIsaaca"
    assert "logic" not in centor
    assert "temperature_c" in centor["inputs"]
    assert "low_risk" in centor["outputs"]


def test_get_scale_unknown_id_raises_key_error() -> None:
    catalog = MockScaleCatalog()
    with pytest.raises(KeyError, match="nonexistent_scale"):
        catalog.get_scale("nonexistent_scale")


def test_typed_descriptors_api() -> None:
    catalog = MockScaleCatalog()
    descriptors = catalog.list_scale_descriptors()

    assert len(descriptors) == len(EXPECTED_SCALE_IDS)
    assert all(isinstance(d, ScaleDescriptor) for d in descriptors)
    assert not hasattr(descriptors[0], "logic")

    asa = catalog.get_scale_descriptor("asa_physical_status_classification")
    assert asa.metadata.id == "asa_physical_status_classification"
    assert "asa_1" in asa.outputs


def test_custom_scales_dir_strips_logic(tmp_path: Path) -> None:
    sample_scale = {
        "schema_version": "0.1.0",
        "metadata": {
            "id": "custom_test_scale",
            "name": "Custom Test Scale",
            "aliases": ["CTS"],
            "domain": "internal medicine",
            "when_to_use": "Testing mock catalog loading.",
            "when_not_to_use": ["Pediatric patients"],
            "source_guideline": "Internal Test",
        },
        "pre_conditions": {
            "inclusion": [
                {
                    "and": [
                        {"field": "age", "op": ">=", "value": 18},
                        {"field": "consent", "op": "==", "value": True},
                    ]
                }
            ],
            "exclusion": [],
        },
        "inputs": {
            "age": {
                "type": "number",
                "description": "Age in years",
                "unit": "years",
                "required": True,
            }
        },
        "logic": {
            "type": "scoring",
            "components": [],
            "thresholds": [],
        },
        "outputs": {
            "normal": {
                "label": "Normal",
                "recommendation": "No action needed.",
                "urgency": "routine",
            }
        },
    }
    (tmp_path / "custom_test_scale.json").write_text(
        json.dumps(sample_scale), encoding="utf-8"
    )

    catalog = MockScaleCatalog(scales_dir=tmp_path)
    scales = catalog.list_scales()

    assert len(scales) == 1
    exposed = scales[0]
    assert exposed["metadata"]["id"] == "custom_test_scale"
    assert "logic" not in exposed
    assert "outputs" in exposed
    # Verify compound condition alias is preserved in JSON output
    assert "and" in exposed["pre_conditions"]["inclusion"][0]


def test_duplicate_scale_id_raises_value_error(tmp_path: Path) -> None:
    raw = json.loads((DEFAULT_SCALES_DIR / "centor_mcisaac.json").read_text(encoding="utf-8"))
    (tmp_path / "a.json").write_text(json.dumps(raw), encoding="utf-8")
    (tmp_path / "b.json").write_text(json.dumps(raw), encoding="utf-8")

    catalog = MockScaleCatalog(scales_dir=tmp_path)
    with pytest.raises(ValueError, match="Duplicate scale id"):
        catalog.list_scales()


def test_missing_scales_dir_raises_file_not_found(tmp_path: Path) -> None:
    catalog = MockScaleCatalog(scales_dir=tmp_path / "does_not_exist")
    with pytest.raises(FileNotFoundError):
        catalog.list_scales()


def test_module_level_convenience_functions() -> None:
    scales = list_scales()
    assert len(scales) == len(EXPECTED_SCALE_IDS)

    gdm = get_scale("gdm_glucose_diagnosis")
    assert gdm["metadata"]["id"] == "gdm_glucose_diagnosis"
    assert "logic" not in gdm
