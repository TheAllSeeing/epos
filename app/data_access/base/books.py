

from abc import abstractmethod
from typing import Sequence

from app.data_access.base.base_crud import CrudDataAccess
from app.models.book import BookResource
from app.models.chapter import ChapterResource
from app.models.enums import BookStatus


class BooksDataAccess(CrudDataAccess[BookResource]):
    @abstractmethod
    def search(
        self,
        *,
        include_deleted: bool = False,
        title: str | None = None,
        status: BookStatus | None = None,
    ) -> Sequence[BookResource]:
        """Search books by title / status."""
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
                    chapter: ChapterResource) -> Sequence[ChapterResource]:
        ...

    def remove_chapter(
        self,
        user_id: str,
        book_id: str,
        chapter_id: int,
    ) -> Sequence[ChapterResource]:
        """Remove a chapter from the book."""
        ...