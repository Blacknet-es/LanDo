from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class OllamaModel:
    name: str
    size: int | None = None
    modified_at: str | None = None


class OllamaCatalogUnavailable(Exception):
    pass


class OllamaCatalogInvalidResponse(Exception):
    pass


class OllamaModelCatalog(Protocol):
    async def list_models(self, base_url: str) -> list[OllamaModel]: ...


class ListOllamaModelsUseCase:
    def __init__(
        self,
        base_url: str,
        catalog: OllamaModelCatalog,
    ) -> None:
        self._base_url = (base_url or "http://host.docker.internal:11434").rstrip("/")
        self._catalog = catalog

    async def execute(self) -> tuple[str, list[OllamaModel]]:
        return self._base_url, await self._catalog.list_models(self._base_url)
