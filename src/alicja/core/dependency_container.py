from dishka import Provider, Scope, from_context, provide

from alicja.core.config import Config
from alicja.scale_catalog.interfaces import ICatalogClient
from alicja.scale_catalog.mock_catalog_client import MockCatalogClient


class DependencyContainer(Provider):
    config = from_context(provides=Config, scope=Scope.APP)

    @provide(scope=Scope.REQUEST)
    def get_catalog_client(self, config: Config) -> ICatalogClient:
        if config.catalog_backend == "mock":
            return MockCatalogClient(config.scales_dir)
        raise ValueError(f"Unsupported catalog backend: {config.catalog_backend}")
