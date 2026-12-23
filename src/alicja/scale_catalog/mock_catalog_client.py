from pathlib import Path
from typing import Any

from alicja.scale_catalog.interfaces import ICatalogClient
from mock_scale_catalog import MockScaleCatalog

class MockCatalogClient(ICatalogClient):
    def __init__(self, scales_dir: Path | str | None = None) -> None:
        self._catalog = MockScaleCatalog(scales_dir=scales_dir)

    async def get_all_scales(self) -> list[dict[str, Any]]:
        return self._catalog.list_scales()

    async def get_single_scale(self, scale_id: str) -> dict[str, Any]:
        return self._catalog.get_scale(scale_id)