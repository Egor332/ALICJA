# Spec: Configuration, Startup & Dependency Injection

> **Status**: Active — reflects current implementation in `src/alicja/`.

## 1. Configuration Model (`src/alicja/core/config.py`)
Configuration is split into two layers combined under `Config`:
- **Non-secret experiment & DI config (`Config(BaseModel)`)**:
  - Loaded from YAML via `Config.from_yaml(path)` (default: `configs/default.yaml`).
  - Strict schema (`extra="forbid"`); unknown keys fail validation and a `secrets:` key in YAML is rejected.
  - Current fields: `catalog_backend: Literal["mock"] = "mock"`, `scales_dir: Path | None = None`.
- **Secrets (`Secrets(BaseSettings)`)**:
  - Loaded from `.env` with prefix `ALICJA_` (template in `.env.example`, `.env` gitignored).
  - Attached to `Config.secrets` with `exclude=True` so `model_dump()` / `model_dump_json()` never serialize secrets.

## 2. Startup & CLI Entrypoint (`src/alicja/__init__.py`)
- Entrypoint script `alicja` (`alicja:main`) accepts `-c` / `--config <path>` (default: `configs/default.yaml`).
- Loads `Config.from_yaml(args.config)` at startup.

## 3. Dependency Injection (`src/alicja/core/dependency_container.py`)
- Built on `dishka` (`DependencyContainer(Provider)`).
- `Config` is injected from the Composition Root via `from_context(provides=Config, scope=Scope.APP)` (`make_async_container(DependencyContainer(), context={Config: config})`).
- Providers select concrete implementations from `Config` (see component specs for individual bindings).

## 4. Verification (`tests/test_config.py`)
- Unit tests cover YAML loading, `.env` loading, missing/invalid/unknown-key YAML errors, secret exclusion from dumps, CLI argument parsing, and Dishka container resolution.
- Run with `uv run pytest` and `uv run ruff check src tests`.
