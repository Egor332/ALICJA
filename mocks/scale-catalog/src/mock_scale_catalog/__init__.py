"""Mock Scale Catalog package for the ALICJA Orchestrator."""

from mock_scale_catalog.catalog import (
    DEFAULT_SCALES_DIR,
    MockScaleCatalog,
    get_scale,
    list_scales,
)
from mock_scale_catalog.models import (
    AlgorithmMetadata,
    Condition,
    InputSpec,
    Operator,
    OutputSpec,
    PreConditions,
    ScaleDescriptor,
)

__all__ = [
    "DEFAULT_SCALES_DIR",
    "AlgorithmMetadata",
    "Condition",
    "InputSpec",
    "MockScaleCatalog",
    "Operator",
    "OutputSpec",
    "PreConditions",
    "ScaleDescriptor",
    "get_scale",
    "list_scales",
]
