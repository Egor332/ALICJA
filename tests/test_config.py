import asyncio
from pathlib import Path

import pytest
from dishka import make_async_container
from pydantic import SecretStr, ValidationError

from alicja import parse_args
from alicja.core.config import DEFAULT_CONFIG_PATH, Config, Secrets
from alicja.core.dependency_container import DependencyContainer
from alicja.scale_catalog.interfaces import ICatalogClient
from alicja.scale_catalog.mock_catalog_client import MockCatalogClient


class   _TestSecrets(Secrets):
    """Test-only subclass to verify Secrets env/.env loading without adding unused prod fields."""

    api_key: SecretStr | None = None


def test_default_yaml_loads_and_validates() -> None:
    config = Config.from_yaml(DEFAULT_CONFIG_PATH, secrets=Secrets(_env_file=None))
    assert isinstance(config, Config)


def test_custom_yaml_is_loaded(tmp_path: Path) -> None:
    cfg_file = tmp_path / "exp.yaml"
    cfg_file.write_text(
        "catalog_backend: mock\nscales_dir: ./custom_scales\n",
        encoding="utf-8",
    )

    config = Config.from_yaml(cfg_file, secrets=Secrets(_env_file=None))
    assert config.catalog_backend == "mock"
    assert config.scales_dir == Path("custom_scales")


def test_dotenv_is_loaded(tmp_path: Path) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text("ALICJA_API_KEY=from-dotenv\n", encoding="utf-8")

    secrets = _TestSecrets(_env_file=env_file)
    assert secrets.api_key is not None
    assert secrets.api_key.get_secret_value() == "from-dotenv"


def test_missing_yaml_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        Config.from_yaml(tmp_path / "missing.yaml")


def test_invalid_yaml_value_raises(tmp_path: Path) -> None:
    cfg_file = tmp_path / "invalid_value.yaml"
    cfg_file.write_text("catalog_backend: nonexistent_backend\n", encoding="utf-8")

    with pytest.raises(ValidationError):
        Config.from_yaml(cfg_file, secrets=Secrets(_env_file=None))


def test_unknown_yaml_key_raises(tmp_path: Path) -> None:
    cfg_file = tmp_path / "unknown_key.yaml"
    cfg_file.write_text("catalog_bakcend: mock\n", encoding="utf-8")

    with pytest.raises(ValidationError):
        Config.from_yaml(cfg_file, secrets=Secrets(_env_file=None))


def test_non_mapping_yaml_raises(tmp_path: Path) -> None:
    cfg_file = tmp_path / "list.yaml"
    cfg_file.write_text("- item1\n- item2\n", encoding="utf-8")

    with pytest.raises(ValueError, match="Expected a YAML mapping"):
        Config.from_yaml(cfg_file)


def test_secrets_are_not_dumped(tmp_path: Path) -> None:
    cfg_file = tmp_path / "exp.yaml"
    cfg_file.write_text("catalog_backend: mock\n", encoding="utf-8")

    secret = _TestSecrets(_env_file=None, api_key=SecretStr("super-secret-value"))
    config = Config.from_yaml(cfg_file, secrets=secret)

    dumped = config.model_dump()
    dumped_json = config.model_dump_json()
    assert "secrets" not in dumped
    assert "secrets" not in dumped_json
    assert "super-secret-value" not in dumped_json


def test_secrets_in_yaml_rejected(tmp_path: Path) -> None:
    cfg_file = tmp_path / "leaked.yaml"
    cfg_file.write_text("secrets:\n  api_key: super-secret\n", encoding="utf-8")

    with pytest.raises(ValueError, match="Secret values must not be placed"):
        Config.from_yaml(cfg_file)


def test_parse_args_config_flag() -> None:
    assert parse_args([]).config == DEFAULT_CONFIG_PATH
    assert parse_args(["--config", "configs/exp_01.yaml"]).config == Path(
        "configs/exp_01.yaml"
    )
    assert parse_args(["-c", "configs/exp_02.yaml"]).config == Path(
        "configs/exp_02.yaml"
    )


def test_dependency_container_resolves_config_from_context() -> None:
    async def _run() -> None:
        config = Config(catalog_backend="mock", secrets=Secrets(_env_file=None))
        container = make_async_container(
            DependencyContainer(),
            context={Config: config},
        )
        try:
            assert await container.get(Config) is config
            async with container() as request_container:
                client = await request_container.get(ICatalogClient)
                assert isinstance(client, MockCatalogClient)
        finally:
            await container.close()

    asyncio.run(_run())
