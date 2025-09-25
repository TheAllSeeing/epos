from abc import ABC, abstractmethod
from typing import List, Optional

from app.models.public_book import PublicBookResource


class PublicBookProvider(ABC):
    """Abstract base class for providers that fetch public book data."""

    @abstractmethod
    async def search_by_author_and_title(self, author: str = None, title: str = None, skip: int = 0, limit: int = 40) -> List[PublicBookResource]:
        ...

    @abstractmethod
    async def search_by_isbn(self, isbn: str) -> list[PublicBookResource] | None:
        """
        Search for a book by ISBN.

        Args:
            isbn: The ISBN to search for

        Returns:
            A PublicBookResource object if found, None otherwise
        """
        pass