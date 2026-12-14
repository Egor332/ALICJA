# ALICJA Orchestrator — Agent Context

> **Precedence Note**: This file provides general project direction, architecture context, and default conventions—not an immutable specification. If a direct user prompt contradicts or refines anything in this document, **always prioritize the user's direct prompt**.

## 1. Project Overview

**ALICJA** is a multi-team clinical decision support system built around deterministic, auditable execution of medical scoring scales. This repository (`ALICJA`) is a **standalone repository** for the **ALICJA Orchestrator**, the **Scale Repository Communication Protocol**, and the author's **Master's Thesis** implementation and evaluation.

### Relationship to OpenCDT
This project builds on **[OpenCDT](https://github.com/aspalinka/OpenCDT/tree/main/opencdt)** (*Open Clinical Decision Tools*), an open-source neuro-symbolic infrastructure implemented as a Model Context Protocol (MCP) server:
- **OpenCDT's core principle**: Separate probabilistic language understanding (LLM) from deterministic symbolic rule evaluation (`numexpr`, constraint-aware auto-fill for mutually exclusive items, and exact min/max score range enumeration when parameters are `null`/missing).
- **OpenCDT MCP tools**: `search_scales`, `get_scale`, `calculate_score`, `list_scales`.
- **ALICJA's role**: Addresses key limitations observed in OpenCDT's stress-test evaluation (scaling tool selection to hundreds of scales, hard-negative / out-of-scope boundary handling, short sparse notes, contradiction propagation, and standardized scale interfaces).

---

## 2. Core Goal & Scope

**Primary Goal**: Implement, optimize, and evaluate the **Retrieve–Evaluate–Extract (REE)** orchestrator architecture and a standardized communication protocol with the clinical scale repository.

### In Scope
1. **Scale Interface Standardization**: Define and expose a consistent JSON interface for clinical scales (descriptions, inclusion/exclusion criteria, typed parameters with synonyms and units, and response schemas—without hard `required` stop conditions so partial scoring remains supported).
2. **Scale Selection (`Retrieve + Evaluate` + `Fast-Path`)**:
   - **Fast-Path (Deterministic)**: Guarantee 100% selection when a clinical note explicitly names a scale (full names, abbreviations, aliases, or common typos).
   - **Retrieve**: Lightweight candidate reduction (e.g., BM25 + dense vector embeddings / hybrid / reranker) to narrow hundreds of scales down to a small candidate pool without overloading LLM context.
   - **Evaluate (Veto)**: LLM-based verification over the small candidate pool to enforce clinical applicability (inclusion/exclusion criteria), veto inapplicable scales, and provide relative justification.
3. **Parameter Extraction (`Extract`)**:
   - Extract scale-specific parameters solely from the patient note into structured JSON.
   - Handle medical synonyms/jargon, negations, and historical context.
   - Enforce **zero hallucination**: missing parameters must be explicitly emitted as `null`.
   - **Contradiction / Conflict Detection**: Identify conflicting evidence in notes, distinguishing true clinical conflicts from expected temporal changes over time.
   - **Unit Conversion**: Deterministic unit conversion (integrating with a unit conversion component developed by another team).

### Out of Scope
- Final clinical interpretation of returned scale scores and generation of the end-user natural-language response.

---

## 3. Architecture: Retrieve–Evaluate–Extract (REE)

REE decomposes clinical tool orchestration into three sequential stages:
1. **Retrieve** (plus deterministic **Fast-Path**): Reduces a large catalog of clinical scales into a small, high-recall candidate set.
2. **Evaluate**: An LLM inspects the candidate scales' inclusion/exclusion criteria against the patient note and vetoes clinically inapplicable scales (preventing false positives on hard negatives).
3. **Extract**: Given the selected scale(s) and their explicit parameter schemas, the LLM extracts only the required variables (reducing hallucinations compared to unconstrained extraction), followed by deterministic unit conversion and conflict checking.

### Target Scale Interface Schema (Draft Reference)
Each scale exposes a structured JSON interface aligned 1-to-1 with orchestrator tasks:
- `scale_id`, `name`, `aliases`
- `description`: `summary`, `applicability` (`inclusion_criteria`, `exclusion_criteria`), `clinical_domain`
- `parameters`: `properties` with `type`, `unit`, `description`, `synonyms`, `nullable: true` (avoiding hard `required` blocking)
- `response`: `score_range`, `fields` (`score`, `missing_parameters`, `interpretation`)

---

## 4. Implementation & Research Roadmap

1. **Scale Repository & Interface Standardization**: Unify the JSON scale interface schema and expose consistent repository interfaces.
2. **Scale Search Engine (`Retrieve + Evaluate + Fast-Path`)**:
   - `2a` Retrieve: Literature deep-dive + implementation of retrieval (BM25, dense embeddings, hybrid/reranker) + quick retrieval-only evaluation.
   - `2b` Evaluate: Add LLM veto stage over small candidate pools; empirically verify whether and how much LLM evaluation improves over Retrieve alone.
   - `2c` Fast-Path: Deterministic matching for explicitly named scales.
3. **Comprehensive Search Evaluation**: Measure scale selection quality and analyze the impact of LLM model choice on *Evaluate* quality and cost.
4. **Parameter Extraction (`Extract`)**: Structured JSON extraction (synonyms, negations, `null` for missing values), contradiction detection, and integration of external deterministic unit conversion.
5. **Comprehensive Extraction Evaluation**: Measure extraction accuracy and conflict-detection accuracy (true conflicts vs. temporal changes).
6. **Full System Integration**: Connect scale repository, *Retrieve*, *Evaluate*, *Extract*, conflict detection, and unit conversion into a unified orchestrator pipeline.
7. **End-to-End Evaluation & Architecture Comparison**: Run a frozen end-to-end benchmark (quality, latency, token usage) and compare REE against architectures built by other teams.
8. **Research Synthesis**: Error analysis, results synthesis, and Master's thesis conclusions.

## 5. Key Literature Foundations

- **MedCalc-Bench (2024)** (`arXiv:2406.12036`): Motivates deterministic clinical calculators due to LLM extraction/arithmetic failure modes.
- **RAG-MCP (2025)** (`arXiv:2505.03275`): Demonstrates MCP tool-selection degradation as tool count grows; serves as the primary architectural foundation for REE.
- **MetaTool (ICLR 2024)** & **EASYTOOL (2024)** (`arXiv:2401.06201`): Show accuracy degradation with large candidate sets and motivate standardized, concise tool descriptions.
- **Gorilla (2023)** (`arXiv:2305.15334`), **ToolRerank (2024)** (`arXiv:2403.06551`), **Re-Invoke (2024)** (`arXiv:2408.01875`): Inform BM25 limitations, dense retrieval + reranking, and deterministic/offline indexing strategies.
- **Model Context Protocol (MCP)**: Standard protocol underlying OpenCDT's tool-serving layer.

---

## 6. Tech Stack & Engineering Guidelines

- **Language & Tooling**: Python 3.12+, `uv` (package/environment management), `pytest` (testing), `ruff` (linting & formatting).
- **Planned Repository Structure (Tentative)**: Likely structured as a `uv` workspace (multi-package layout) separating the **`orchestrator`** app and **`scale-server`** app into distinct packages with their own `pyproject.toml` dependencies (and optionally shared schema/contract definitions), while sharing a root `uv.lock` and dev tooling.
- **Neuro-Symbolic Separation**: Keep clinical scoring, unit conversion, and fast-path scale matching strictly deterministic; isolate probabilistic reasoning to LLM *Evaluate* and *Extract* steps.
- **Auditability & Reproducibility**: Every experiment and evaluation run should log model identifiers, prompt/schema versions, latency, and token usage. Never fabricate or guess missing clinical parameters—always use `null`.

---

## 7. External References

- **OpenCDT Repository**: https://github.com/aspalinka/OpenCDT/tree/main/opencdt
- **Experiments Plan**: [Plan Badań — Orchestrator Systemu ALICJA](https://docs.google.com/document/d/1bxvJszCrPUYSXtY_iaTpvzyBPQPgvTluB1SPJNBMxpY/edit)
- **Architecture & Idea**: [ALICJA: Projekt Orchestratora Oraz Protokołu Komunikacji Ze Zbiorem Skal](https://docs.google.com/document/d/18IH1ljHNP3xoD6NXFrxoGVOCsmWv1Bb7wVl1TFi3RhI/edit)
- **Literature Review**: [Initial Literature Review Notes](https://docs.google.com/document/d/1pk2HF7lcaJyVBWz7XwPp72tO93lgF5KS290asMamMQw/edit)
