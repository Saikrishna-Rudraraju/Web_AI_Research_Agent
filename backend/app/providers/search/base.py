"""Abstract interface every search provider must implement."""
from abc import ABC, abstractmethod

from app.schemas.schemas import SearchResult


class SearchProvider(ABC):
    @abstractmethod
    async def search(self, query: str, limit: int = 5) -> list[SearchResult]:
        ...
