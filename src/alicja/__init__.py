import argparse
from collections.abc import Sequence
from pathlib import Path

from alicja.core.config import DEFAULT_CONFIG_PATH, Config


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="alicja",
        description="ALICJA clinical scoring orchestrator.",
    )
    parser.add_argument(
        "-c",
        "--config",
        type=Path,
        default=DEFAULT_CONFIG_PATH,
        help=f"Path to YAML experiment config file (default: {DEFAULT_CONFIG_PATH}).",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> None:
    args = parse_args(argv)
    config = Config.from_yaml(args.config)
    print(f"Loaded ALICJA config from {args.config}: {config.model_dump()}")
