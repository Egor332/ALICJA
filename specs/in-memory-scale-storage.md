# Spec: Scale Catalog Client & In-Memory Scale Storage (Orchestrator)

> **Status**: Partially Implemented — `ICatalogClient` and `MockCatalogClient` are implemented; in-memory storage & caching remain TBD.

## 1. Scale Catalog Client (`src/alicja/scale_catalog/`)
- **`interfaces.py`**: `ICatalogClient` abstract interface defining async methods:
  - `get_all_scales() -> list[dict[str, Any]]`
  - `get_single_scale(scale_id: str) -> dict[str, Any]`
- **`mock_catalog_client.py`**: `MockCatalogClient(ICatalogClient)` adapter wrapping the workspace package `mock-scale-catalog` (`MockScaleCatalog(scales_dir=...)`).
- **DI Binding (`src/alicja/core/dependency_container.py`)**: Provided at `Scope.REQUEST`; resolves `MockCatalogClient(config.scales_dir)` when `config.catalog_backend == "mock"`.

## 2. In-Memory Scale Storage & Caching *(TBD)*
- Hold loaded canonical scale descriptors and derived retrieval/matching artifacts (Fast-Path index, BM25 index, dense embeddings) in memory inside the Orchestrator.
- Fetch scale descriptions via `ICatalogClient` on Orchestrator startup and inject into `InMemoryScaleStore` as a `Scope.APP` singleton via `dishka`.
- *TBD*: Snapshot / reload model if the catalog updates while running.
- *TBD*: Persistence/caching strategy (in-memory only vs. local disk cache vs. external store) and cache invalidation keys (catalog version, model ID, projection version).
