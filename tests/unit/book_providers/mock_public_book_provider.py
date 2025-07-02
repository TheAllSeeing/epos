from typing import List, Optional

from app.book_providers.public_book_provider import PublicBookProvider
from app.models.public_book import PublicBookResource


class MockPublicBookProvider(PublicBookProvider):
    """Mock implementation of PublicBookProvider for testing."""

    def __init__(self):
        self.title_search_results = {}
        self.author_search_results = {}
        self.isbn_search_results = {}


    async def search_by_author_and_title(self, author: str = None, title: str = None, skip: int = 0, limit: int = 40) -> List[PublicBookResource]:
        if author and title:
            return [book for book in await self._search_by_title(title, limit) if book in await self._search_by_author(author, limit)]
        if author:
            return await self._search_by_author(author, limit)
        if title:
            return await self._search_by_title(title, limit)
        raise ValueError('No author or title')


    async def _search_by_title(self, title: str, limit: int = 40) -> List[PublicBookResource]:
        """
        Return mock results for title search.

        Args:
            title: The title to search for
            limit: Maximum number of results to return

        Returns:
            A list of PublicBookResource objects
        """
        return self.title_search_results.get(title, [])[:limit]

    async def _search_by_author(self, author: str, limit: int = 40) -> List[PublicBookResource]:
        """
        Return mock results for author search.

        Args:
            author: The author to search for
            limit: Maximum number of results to return

        Returns:
            A list of PublicBookResource objects
        """
        return self.author_search_results.get(author, [])[:limit]

    async def search_by_isbn(self, isbn: str) -> PublicBookResource | None:
        """
        Return mock result for ISBN search.

        Args:
            isbn: The ISBN to search for

        Returns:
            A PublicBookResource object if found, None otherwise
        """
        return self.isbn_search_results.get(isbn)

    def add_title_search_result(self, title: str, results: List[PublicBookResource]) -> None:
        """
        Add mock results for title search.

        Args:
            title: The title to search for
            results: The results to return
        """
        self.title_search_results[title] = results

    def add_author_search_result(self, author: str, results: List[PublicBookResource]) -> None:
        """
        Add mock results for author search.

        Args:
            author: The author to search for
            results: The results to return
        """
        self.author_search_results[author] = results

    def add_isbn_search_result(self, isbn: str, result: PublicBookResource) -> None:
        """
        Add mock result for ISBN search.

        Args:
            isbn: The ISBN to search for
            result: The result to return
        """
        self.isbn_search_results[isbn] = result

