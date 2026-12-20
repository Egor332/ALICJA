"""Pydantic models for canonical scale descriptors exposed to the Orchestrator.

Matches the upstream `ClinicalAlgorithm` schema from `ALICJA-algorytmy-reprezentacja`,
deliberately excluding the execution-only `logic` section.
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

Operator = Literal["==", "!=", ">", ">=", "<", "<=", "between", "in"]


class AlgorithmMetadata(BaseModel):
    id: str = Field(..., description="Unique snake_case scale identifier")
    name: str
    aliases: list[str] = Field(default_factory=list)
    domain: str
    when_to_use: str
    when_not_to_use: list[str] = Field(default_factory=list)
    source_guideline: str
    version: str = "0.1.0"


class Condition(BaseModel):
    field: str | None = None
    op: Operator | None = None
    value: Any | None = None
    reason: str | None = None

    and_: list[Condition] | None = Field(default=None, alias="and")
    or_: list[Condition] | None = Field(default=None, alias="or")

    model_config = ConfigDict(populate_by_name=True)


class PreConditions(BaseModel):
    inclusion: list[Condition] = Field(default_factory=list)
    exclusion: list[Condition] = Field(default_factory=list)


class InputSpec(BaseModel):
    type: Literal["number", "boolean", "enum", "sub_scale"]
    description: str
    unit: str | None = None
    accepted_units: list[str] = Field(default_factory=list)
    allowed_values: list[str] | None = None
    physiological_range: tuple[float, float] | None = None
    required: bool = True
    default_if_absent: Any | None = None


class OutputSpec(BaseModel):
    label: str
    recommendation: str
    urgency: Literal["routine", "urgent", "emergency"] = "routine"


class ScaleDescriptor(BaseModel):
    """Orchestrator-facing canonical scale descriptor (without `logic`)."""

    model_config = ConfigDict(extra="ignore")

    schema_version: str = "0.1.0"
    metadata: AlgorithmMetadata
    pre_conditions: PreConditions = Field(default_factory=PreConditions)
    inputs: dict[str, InputSpec]
    outputs: dict[str, OutputSpec] = Field(default_factory=dict)
