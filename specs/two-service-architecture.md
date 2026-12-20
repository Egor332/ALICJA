# Spec: Two-Service Architecture (Scale Catalog Server & Orchestrator)

> **Status**: Draft / Declaration — high-level boundary agreed; detailed structure, protocol, and contracts are TBD.

## 1. Core Principle
Separate **scale metadata exposure** from both **orchestration** and **scale score execution**:
- **Scale Catalog Server**: Independent service owning and exposing canonical scale descriptions so the scale repository can evolve on its own lifecycle.
- **Orchestrator**: Consumes scale descriptions from the Scale Catalog Server on startup (for the experimental setup) and executes the REE pipeline (Fast-Path, Retrieve, Evaluate, Extract).
- **Scale Execution Service** *(out of scope for this spec)*: Separate component responsible for deterministic score computation given `(scale_id, parameters)`.

## 2. Scale Catalog Server Responsibilities
- Expose canonical scale JSON descriptions (model-agnostic; does not own retrieval/embedding models in the experimental setup).
- Strip execution-only fields (specifically `logic` from upstream definitions in `ALICJA-algorytmy-reprezentacja`) before exposing scale descriptions to the Orchestrator.
- *TBD: Exact endpoints / transport protocol (REST vs. MCP).*
- *TBD: Catalog versioning / manifest format.*
- *TBD: Backing storage / integration mechanism with the upstream scale repository.*

## 3. Orchestrator Responsibilities
- Fetch the full catalog of scale descriptions from the Scale Catalog Server on startup.
- Project canonical scale JSONs into stage-specific views (Fast-Path, BM25, Embeddings, LLM Evaluate, LLM Extract).
- *TBD: Sync / refresh strategy when catalog changes while running.*
- *TBD: Failure handling when Scale Catalog Server is unavailable at startup.*

## 4. Communication Contract
- *TBD: Request/response schemas, authentication, error handling, and transport choice.*
