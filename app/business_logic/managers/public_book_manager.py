from typing import List, Optional

from loguru import logger

from app.book_providers.public_book_provider import PublicBookProvider
from app.business_logic.exceptions import BadInputException
from app.models.public_book import PublicBookResource


class PublicBookManager:
    """Manager for public books from external APIs."""

    def __init__(self, book_provider: PublicBookProvider):
        self.book_provider = book_provider

    async def search_books(
        self, 
        title: str | None = None, 
        author: str | None = None, 
        isbn: str | None = None,
        skip: int = 0,
        limit: int = 40
    ) -> List[PublicBookResource]:
        """
        Search for books using the provided criteria.

        Args:
            title: Optional title to search for
            author: Optional author to search for
            isbn: Optional ISBN to search for
            limit: Maximum number of results to return

        Returns:
            A list of PublicBookResource objects

        Raises:
            ValueError: If no search criteria are provided or if ISBN is provided along with other criteria
        """

        # Check if ISBN is provided along with other criteria
        if isbn and (title or author):
            raise BadInputException("ISBN cannot be used with other search parameters")

        if isbn:
            logger.info(f"Searching for book with ISBN: {isbn}")
            result = await self.book_provider.search_by_isbn(isbn)
            return [result] if result else []

        if title or author:
            logger.info(f"Searching for books", title=title, author=author)
            return await self.book_provider.search_by_author_and_title(author, title, skip, limit)

        raise BadInputException("At least one search parameter (title, author, or isbn) must be provided")
