from abc import ABC, abstractmethod
from typing import Any

class ICatalogClient(ABC):
    @abstractmethod
    async def get_all_scales(self) -> list[dict[str, Any]]:
        pass

    @abstractmethod
    async def get_single_scale(self, scale_id: str) -> dict[str, Any]:
        pass