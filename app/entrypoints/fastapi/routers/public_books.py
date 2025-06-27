from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query

from app.business_logic.exceptions import BadInputException
from app.business_logic.managers.public_book_manager import PublicBookManager
from app.models.public_book import PublicBookResource


class PublicBooksRouter(APIRouter):
    """Router for public books endpoints."""

    def __init__(self, manager: PublicBookManager):
        super().__init__()
        self._manager = manager
        self._register_routes()

    def _register_routes(self):
        self.get("")(self._search_books)

    async def _search_books(
        self,
        title: str | None = Query(None, description="Book title to search for"),
        author: str | None = Query(None, description="Author name to search for"),
        isbn: str | None = Query(None, description="ISBN to search for"),
        skip: int = Query(0, description="Number of results to skip"),
        limit: int = Query(None, description="Number of results to return"),
    ) -> List[PublicBookResource]:
        """
        Search for public books using the provided criteria.
        
        At least one of title, author, or isbn must be provided.
        If isbn is provided, title and author must not be provided.
        """
        try:
            if not any([title, author, isbn]):
                raise BadInputException("At least one search parameter (title, author, or isbn) must be provided")
            
            if isbn and (title or author):
                raise BadInputException("ISBN cannot be used with other search parameters")
            
            return await self._manager.search_books(
                title=title,
                author=author,
                isbn=isbn,
                skip=skip,
                limit=limit,
            )
        except ValueError as e:
            # Convert ValueError to HTTPException
            raise HTTPException(status_code=422, detail=str(e))