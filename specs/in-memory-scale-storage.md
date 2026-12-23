# Spec: In-Memory Scale Storage & Caching (Orchestrator)

> **Status**: Early Declaration / Placeholder — approach and trade-offs are still under discussion; majority intentionally left TBD.

## 1. Intent
Define how the Orchestrator stores and caches:
1. Canonical scale descriptions fetched from the Scale Catalog Server.
2. Derived retrieval and matching artifacts (Fast-Path index, BM25 index, dense embeddings).

## 2. Current Working Idea (Subject to Revision)
- Hold loaded canonical scale descriptors and active retrieval indexes in memory at runtime inside the Orchestrator.
- *Open question*: Whether and how to persist/cache derived artifacts (e.g., embeddings) across restarts vs. externalizing index storage.

## 3. Lifecycle & Injection
- Scale descriptions are fetched from the configured `ICatalogClient` on Orchestrator startup and injected into `InMemoryScaleStore` as a `Scope.APP` singleton via `dishka`.
- *TBD: Snapshot / reload model if the catalog updates.*

## 4. Persistence & Caching Strategy
- *TBD: In-memory only vs. local disk cache vs. external store (e.g., vector DB / Redis).*
- *TBD: Cache invalidation keys (catalog version, model ID, projection version).*

## 5. Open Questions / Disagreements to Resolve
- *TBD: Capture specific concerns and alternative approaches here as we iterate.*
