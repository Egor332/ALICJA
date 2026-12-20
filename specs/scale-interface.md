# Spec: Scale Interface & Stage Projections

> **Status**: Draft — aligns orchestrator-facing scale metadata with the upstream scale repository (`ALICJA-algorytmy-reprezentacja`). Exact final wire schema is still evolving.

## 1. Core Design Principle: Single Canonical JSON → Stage Views
Each scale is exposed to the orchestrator as **one canonical JSON descriptor** (no duplicated "mega-JSON"). Inside the orchestrator, lightweight pure functions project that descriptor into stage-specific views:

- **Fast-Path**: `name` and strict scale `aliases` (only actual names/abbreviations/typos, not generic clinical phrases).
- **Retrieve (BM25 + Embeddings)**: positive clinical fields (`name`, `aliases`, `domain`, summary / `when_to_use`, inclusion criteria, parameter names/descriptions/synonyms).
  - **Important**: Deliberately **exclude** exclusion criteria (`when_not_to_use` / `exclusion_criteria`) from BM25 and embeddings so excluded conditions/populations do not trigger false matches.
- **Evaluate (LLM Veto)**: compact applicability card (`scale_id`, `name`, summary, inclusion criteria, exclusion criteria, parameter names).
- **Extract (LLM)**: full `parameters` / `inputs` schema (`type`, `unit`, `accepted_units`, `allowed_values`, `description`, `synonyms`, `nullable: true`). No hard `required` stop condition in the catalog so partial scoring remains supported.

---

## 2. Boundary With Upstream Scale Repository (`ALICJA-algorytmy-reprezentacja`)
The upstream scale repository (local checkout: `C:\Users\kegor\source\repos\ALICJA-OLA\ALICJA-algorytmy-reprezentacja`) defines clinical algorithms via `ClinicalAlgorithm` (`schema.py`) with these top-level sections:
- `schema_version`
- `metadata`: `id`, `name`, `aliases`, `domain`, `when_to_use`, `when_not_to_use`, `source_guideline`, `version`
- `pre_conditions`: structured `inclusion` / `exclusion` `Condition` rules (`field`, `op`, `value`, `reason`)
- `inputs`: `dict[str, InputSpec]` (`type`: `number | boolean | enum | sub_scale`, `description`, `unit`, `accepted_units`, `allowed_values`, `physiological_range`, `required`, `default_if_absent`)
- `logic`: `scoring | rule_classification | piecewise_formula | dag`
- `outputs`: `dict[str, OutputSpec]` (`label`, `recommendation`, `urgency`)

### What Must NOT Be Exposed to the Orchestrator
- **`logic` MUST be stripped / excluded** before exposing a scale to the orchestrator. Decision/scoring logic belongs strictly to the Execution Plane—exposing it wastes tokens, encourages LLM arithmetic/shortcuts, and violates neuro-symbolic separation.
- `outputs`, `schema_version`, `metadata`, `pre_conditions`, and `inputs` in the exposed canonical descriptor (`ScaleDescriptor` in `mocks/scale-catalog`). *(Still subject to review if we later decide to omit or summarize `outputs`.)*

### Notable Observations / Open Mapping Questions
- Upstream scale descriptions are currently authored primarily in **Polish** (with mixed Polish/English `aliases`) — retrieval & embedding model selection must account for Polish + English clinical text.
- Upstream `InputSpec` has `accepted_units`, `allowed_values`, `physiological_range`, and `sub_scale`, which are valuable for extraction and unit conversion, but does not yet include `synonyms` (may be added upstream or enriched in the catalog layer).
- Upstream `InputSpec.required` defaults to `true`; the orchestrator's Extract stage should still allow `null` outputs for missing values to prevent hallucination.
- *TBD*: Final canonical JSON field names (whether to adopt the upstream `metadata`/`pre_conditions`/`inputs` structure directly minus `logic`, or normalize into an adapter schema).
