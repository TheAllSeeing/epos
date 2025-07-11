

from abc import abstractmethod
from typing import Sequence

from app.ports.data_access.base.base_crud import CrudDataAccess
from app.models.book import BookResource, BookStatus
from app.models.chapter import ChapterResource


class BooksDataAccess(CrudDataAccess[BookResource]):
    @abstractmethod
    def search(
        self,
        user_id: str,
        *,
        include_deleted: bool = False,
        title: str | None = None,
        status: BookStatus | None = None,
        tag: str | None = None,
        author: str | None = None,
    ) -> Sequence[BookResource]:
        """Search books by title / status / tag / author."""
        ...

    @abstractmethod
    def get_chapters(
        self,
        user_id: str,
        book_id: str,
        include_deleted: bool = False,
    ) -> Sequence[ChapterResource]:
        """Get chapters of a book."""
        ...

    def add_chapter(self,
                    user_id: str,
                    book_id: str,
                    chapter: ChapterResource) -> ChapterResource:
        ...

    def remove_chapter(
        self,
        user_id: str,
        book_id: str,
        chapter_id: int,
    ) -> ChapterResource:
        """Remove a chapter from the book."""
        ...
