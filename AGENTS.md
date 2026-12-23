# ALICJA Orchestrator — Agent Context

> **Precedence**: Direct user prompts always override this file and anything in `specs/`.  If prompt contradict specs, after answearing, you should ask user to modify the specs.

## Project Summary
**ALICJA** is a clinical decision support system built around deterministic, auditable execution of medical scoring scales (building on OpenCDT). This repository implements the **Retrieve–Evaluate–Extract (REE)** orchestrator and its communication protocol with the clinical scale catalog.

## Core Rules
- **Tech Stack**: Python 3.12+, `uv`, `pytest`, `ruff`, `dishka`, `pydantic-settings`. Planned layout: `uv` workspace separating `orchestrator` and `scale-server` (plus optional shared schemas).
- **Dependency Injection**: Use `dishka` (`make_async_container`) with `typing.Protocol` interfaces and config-driven selection in `Provider` modules (`Settings` via `pydantic-settings`). Keep domain classes free of `dishka` imports and construct the container once at the Composition Root.
- **Neuro-Symbolic Separation**: Keep clinical scoring, unit conversion, and fast-path scale matching strictly deterministic. Isolate probabilistic reasoning to LLM *Evaluate* and *Extract* stages.
- **No Execution Logic in Orchestrator**: Never expose scale scoring/decision `logic` to the orchestrator; the orchestrator only consumes scale metadata, applicability criteria, and parameter schemas.
- **Zero Hallucination**: Never fabricate or guess missing clinical parameters—always emit `null` so partial scoring remains possible.
- **Auditability**: Log model identifiers, prompt/schema versions, latency, and token usage for experiments and evaluations.

## Documentation & Specs Index
Read these on demand when working on the corresponding area (do not load all of them upfront):

| File | Status | Read when working on... |
|---|---|---|
| `specs/project-overview.md` | Reference | Project goals, OpenCDT background, REE stages, roadmap, literature, or external links |
| `specs/scale-interface.md` | Draft | Scale JSON schema, REE stage projections, or mapping from the upstream scale repository |
| `specs/two-service-architecture.md` | Draft / TBD | Service boundaries between Scale Catalog Server, Orchestrator, and Execution Service |
| `specs/in-memory-scale-storage.md` | Partial / TBD | `ICatalogClient`, `MockCatalogClient`, and in-memory scale storage/caching in the Orchestrator |
| `specs/config-and-di.md` | Active | YAML/env configuration, CLI startup flags, and Dishka DI container |
