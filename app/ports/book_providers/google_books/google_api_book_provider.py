import aiohttp
from datetime import datetime
from typing import List, Dict, Any
from urllib.parse import quote

from loguru import logger
from pydantic import HttpUrl

from app.ports.book_providers.google_books.config import GoogleBooksConfig
from app.ports.book_providers.public_book_provider import PublicBookProvider
from app.business_logic.exceptions import ServiceUnavailableException, ResourceNotFoundException, BadInputException
from app.models.public_book import PublicBookResource


class GoogleApiBookProvider(PublicBookProvider):
    """Implementation of PublicBookProvider that uses the Google Books API."""

    def __init__(self, google_books_config: GoogleBooksConfig):
        self.api_key = google_books_config.api_key
        self.base_url = f"https://{google_books_config.hostname}/books/v1/volumes"

    async def search_by_author_and_title(self, author: str = None, title: str = None, skip: int = 0, limit: int = 40) -> List[PublicBookResource]:
        logger.debug(f"Searching for books with title: {title}")
        query = ''
        if author:
            query += f"inauthor:{quote(author)}"
            if title:
                query += f","
        if title:
            query += f"intitle:{quote(title)}"
        return await self._execute_search(query, skip, limit)

    async def search_by_isbn(self, isbn: str) -> PublicBookResource | None:
        """
        Search for a book by ISBN using the Google Books API.

        Args:
            isbn: The ISBN to search for

        Returns:
            A PublicBookResource object if found, None otherwise
        """
        logger.debug(f"Searching for book with ISBN: {isbn}")
        query = f"isbn:{quote(isbn)}"
        results = await self._execute_search(query, 0, 1)

        if not results:
            raise ResourceNotFoundException('No book found matching ISBN', ref=isbn)

        return results[0]

    async def _execute_search(self, query: str, skip: int, limit: int | None) -> List[PublicBookResource]:
        """
        Execute a search query against the Google Books API.

        Args:
            query: The search query
            limit: Maximum number of results to return

        Returns:
            A list of PublicBookResource objects

        Raises:
            ServiceUnavailableException: If the Google Books API is unavailable
        """
        limit = limit or 40
        if limit > 40:
            raise BadInputException('Google books API max limit is 40')
        url = f"{self.base_url}?q={query}&startIndex={skip}&maxResults={limit}"
        if self.api_key:
            url += f"&key={self.api_key}"

        # Check if aiohttp is available
        if aiohttp is None:
            timestamp = datetime.now().isoformat()
            raise ServiceUnavailableException(
                message="Google Books API client library (aiohttp) is not available",
                service_name="Google Books API",
                timestamp=timestamp
            )

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    response_data = await response.json()
                    if response.status != 200:
                        raise ServiceUnavailableException(
                            message=f"Google Books API returned error status: {response.status}",
                            service_name="Google Books API",
                            timestamp=datetime.now().isoformat()
                        )

                    data = await response.json()
                    if "items" not in data:
                        logger.warning("No books found")
                        return []

                    return [self._convert_to_public_book(item) for item in data["items"][:limit]]
        except aiohttp.ClientError as e:
            timestamp = datetime.now().isoformat()
            raise ServiceUnavailableException(
                message=f"Error connecting to Google Books API: {str(e)}",
                service_name="Google Books API",
                timestamp=timestamp
            )

    def _convert_to_public_book(self, item: Dict[str, Any]) -> PublicBookResource:
        """
        Convert a Google Books API item to a PublicBookResource.

        Args:
            item: The Google Books API item

        Returns:
            A PublicBookResource object
        """
        volume_info = item.get("volumeInfo", {})

        # Extract ISBN if available
        isbn = None
        for identifier in volume_info.get("industryIdentifiers", []):
            if identifier.get("type") in ["ISBN_10", "ISBN_13"]:
                isbn = identifier.get("identifier")
                break

        # Extract publish date if available
        publish_date = None
        if "publishDate" in volume_info:
            try:
                # Try to parse the date, which might be in various formats
                date_str = volume_info["publishDate"]
                if len(date_str) == 4:  # Just a year
                    publish_date = datetime(int(date_str), 1, 1)
                elif len(date_str) == 7:  # Year and month
                    year, month = date_str.split("-")
                    publish_date = datetime(int(year), int(month), 1)
                else:  # Full date
                    publish_date = datetime.fromisoformat(date_str.replace("-", ""))
            except (ValueError, TypeError):
                logger.warning(f"Could not parse publish date: {volume_info.get('publishedDate')}")

        # Extract cover URL if available
        cover_url = None
        if "imageLinks" in volume_info:
            # Prefer thumbnail, fallback to smallThumbnail
            cover_url_str = volume_info["imageLinks"].get("thumbnail") or volume_info["imageLinks"].get("smallThumbnail")
            if cover_url_str:
                try:
                    cover_url = HttpUrl(cover_url_str)
                except ValueError:
                    logger.warning(f"Invalid cover URL: {cover_url_str}")

        return PublicBookResource(
            id=item.get("id", ""),
            title=volume_info.get("title", "Unknown Title"),
            authors=volume_info.get("authors", []),
            description=volume_info.get("description", ""),
            page_count=volume_info.get("pageCount"),
            isbn=isbn,
            publish_date=publish_date,
            cover_url=cover_url,
            publisher=volume_info.get("publisher")
        )
