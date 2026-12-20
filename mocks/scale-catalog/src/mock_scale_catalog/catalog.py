"""In-process mock Scale Catalog exposing canonical scale descriptors."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from mock_scale_catalog.models import ScaleDescriptor

DEFAULT_SCALES_DIR = Path(__file__).resolve().parents[2] / "scales"


class MockScaleCatalog:
    """Loads upstream scale JSON files and exposes them without execution `logic`.

    Drop upstream JSON files (from `ALICJA-algorytmy-reprezentacja/algorithms/`)
    into `scales_dir` to include them in the catalog.
    """

    def __init__(self, scales_dir: Path | str | None = None) -> None:
        self._scales_dir = Path(scales_dir) if scales_dir is not None else DEFAULT_SCALES_DIR

    @property
    def scales_dir(self) -> Path:
        return self._scales_dir

    def _load_descriptors(self) -> dict[str, ScaleDescriptor]:
        if not self._scales_dir.is_dir():
            raise FileNotFoundError(f"Scales directory does not exist: {self._scales_dir}")

        descriptors: dict[str, ScaleDescriptor] = {}
        for json_path in sorted(self._scales_dir.glob("*.json")):
            raw = json.loads(json_path.read_text(encoding="utf-8"))
            if not isinstance(raw, dict):
                raise TypeError(f"Scale file must contain a JSON object: {json_path}")

            # Strictly strip execution-only scoring/decision logic before exposure.
            sanitized = {k: v for k, v in raw.items() if k != "logic"}
            descriptor = ScaleDescriptor.model_validate(sanitized)

            scale_id = descriptor.metadata.id
            if scale_id in descriptors:
                raise ValueError(f"Duplicate scale id '{scale_id}' found in {json_path}")
            descriptors[scale_id] = descriptor

        return descriptors

    def list_scale_descriptors(self) -> list[ScaleDescriptor]:
        """Return all scales as validated `ScaleDescriptor` models, sorted by `metadata.id`."""
        descriptors = self._load_descriptors()
        return [descriptors[scale_id] for scale_id in sorted(descriptors)]

    def get_scale_descriptor(self, scale_id: str) -> ScaleDescriptor:
        """Return a single scale as a validated `ScaleDescriptor` model by `metadata.id`."""
        descriptors = self._load_descriptors()
        if scale_id not in descriptors:
            raise KeyError(f"Scale not found in catalog: '{scale_id}'")
        return descriptors[scale_id]

    def list_scales(self) -> list[dict[str, Any]]:
        """Exposure method for the Orchestrator: return all canonical scale JSON dicts (no `logic`)."""
        return [
            descriptor.model_dump(mode="json", by_alias=True, exclude_none=True)
            for descriptor in self.list_scale_descriptors()
        ]

    def get_scale(self, scale_id: str) -> dict[str, Any]:
        """Exposure method for the Orchestrator: return one canonical scale JSON dict by id (no `logic`)."""
        return self.get_scale_descriptor(scale_id).model_dump(
            mode="json",
            by_alias=True,
            exclude_none=True,
        )


def list_scales(scales_dir: Path | str | None = None) -> list[dict[str, Any]]:
    """Convenience function to fetch all exposed scale descriptors from the mock catalog."""
    return MockScaleCatalog(scales_dir=scales_dir).list_scales()


def get_scale(scale_id: str, scales_dir: Path | str | None = None) -> dict[str, Any]:
    """Convenience function to fetch a single exposed scale descriptor by id."""
    return MockScaleCatalog(scales_dir=scales_dir).get_scale(scale_id)
