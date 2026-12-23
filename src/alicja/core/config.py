from pathlib import Path
from typing import Any, Literal, Self

import yaml
from pydantic import BaseModel, ConfigDict, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_CONFIG_PATH = Path("configs/default.yaml")


class Secrets(BaseSettings):
    """Secret configuration loaded from environment variables and .env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="ALICJA_",
        extra="ignore",
    )


class Config(BaseModel):
    """Non-secret application and experiment configuration loaded from YAML."""

    model_config = ConfigDict(extra="forbid")

    catalog_backend: Literal["mock"] = "mock"
    scales_dir: Path | None = None
    secrets: Secrets = Field(default_factory=Secrets, exclude=True)

    @classmethod
    def from_yaml(
        cls,
        path: Path | str = DEFAULT_CONFIG_PATH,
        *,
        secrets: Secrets | None = None,
    ) -> Self:
        yaml_path = Path(path)
        if not yaml_path.is_file():
            raise FileNotFoundError(f"Config file not found: {yaml_path}")

        raw = yaml.safe_load(yaml_path.read_text(encoding="utf-8"))
        if raw is None:
            data: dict[str, Any] = {}
        elif isinstance(raw, dict):
            data = raw
        else:
            raise ValueError(
                f"Expected a YAML mapping in {yaml_path}, got {type(raw).__name__}"
            )

        if "secrets" in data:
            raise ValueError(
                f"Secret values must not be placed in {yaml_path}; "
                "use .env or environment variables."
            )

        return cls.model_validate(
            {**data, "secrets": secrets if secrets is not None else Secrets()}
        )
