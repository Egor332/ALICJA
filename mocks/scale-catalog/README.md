# Mock Scale Catalog

In-process mock of the Scale Catalog Server for the ALICJA Orchestrator.

## Adding Scales

Place upstream scale JSON files (from `ALICJA-algorytmy-reprezentacja/algorithms/`) directly into `mocks/scale-catalog/scales/`.

No manual editing is required — `MockScaleCatalog` automatically strips the execution-only `logic` section before exposing scale descriptors to the Orchestrator.

## Usage (from Orchestrator)

```python
from mock_scale_catalog import MockScaleCatalog

catalog = MockScaleCatalog()

# Fetch all canonical scale JSON dicts (without `logic`)
scales = catalog.list_scales()

# Fetch a single scale by metadata.id
centor = catalog.get_scale("centor_mcisaac_score")
```

Typed Pydantic descriptors are also available via `catalog.list_scale_descriptors()` and `catalog.get_scale_descriptor(scale_id)`.
