from datetime import datetime
from typing import Sequence
from uuid import uuid4

from app.data_access.base.books import BooksDataAccess
from app.models.book import BookResource, Book
from app.models.chapter import Chapter, ChapterResource
from app.models.enums import ChapterSection


class BookManager:
    def __init__(self, data_access: BooksDataAccess):
        self._data_access = data_access

    def create(self, user_id: str, book: Book) -> BookResource:
        resource = BookResource(
            **book.model_dump(),
            id=str(uuid4()),
            created_at=datetime.now(),
            updated_at=datetime.now(),
            is_deleted=False
        )
        return self._data_access.create(user_id, resource)

    def update(self, user_id: str, id_: str, book: Book) -> BookResource:
        existing = self._data_access.get(user_id, id_)
        resource = BookResource(
            **book.model_dump(),
            id=existing.id_,
            created_at=existing.created_at,
            updated_at=datetime.now(),
            is_deleted=existing.is_deleted
        )
        return self._data_access.update(user_id, id_, resource)

    def get(self, user_id: str, id_: str) -> BookResource:
        return self._data_access.get(user_id, id_)

    def delete(self, user_id: str, id_: str) -> BookResource:
        return self._data_access.delete(user_id, id_)

    def search(
        self, *, title: str | None = None, status: str | None = None, include_deleted: bool = False
    ) -> Sequence[BookResource]:
        return self._data_access.search(include_deleted=include_deleted, title=title, status=status)

    def add_chapter(self, user_id: str, book_id: str, chapter: Chapter) -> ChapterResource:
        book = self.get(user_id, book_id)
        existing_chapters = self._data_access.get_chapters(user_id, book_id)
        
        # Validate end page doesn't exceed book's page count
        if chapter.end_page > book.page_count:
            raise ValueError(f"Chapter end page ({chapter.end_page}) exceeds book's page count ({book.page_count})")
        
        # Check for conflicts with existing chapters
        sorted_chapters = sorted(existing_chapters, 
                               key=lambda ch: (self._section_order(ch.section), ch.end_page))
        previous_end_page = 0
        for existing in sorted_chapters:
            if previous_end_page < chapter.end_page <= existing.end_page:
                raise ValueError(f"Chapter end page conflicts with existing chapter (end page: {existing.end_page})")
            previous_end_page = existing.end_page

        chapter_resource = ChapterResource(
            **chapter.model_dump(),
            id=str(uuid4()),
            created_at=datetime.now(),
            updated_at=datetime.now(),
            is_deleted=False
        )
        return self._data_access.add_chapter(user_id, book_id, chapter_resource)

    def remove_chapter(self, user_id: str, book_id: str, chapter_id: str) -> Sequence[ChapterResource]:
        return self._data_access.remove_chapter(user_id, book_id, chapter_id)

    def get_chapters(self, user_id: str, book_id: str) -> Sequence[ChapterResource]:
        chapters = self._data_access.get_chapters(user_id, book_id)
        return sorted(chapters, key=lambda ch: (self._section_order(ch.section), ch.end_page))

    @staticmethod
    def _section_order(section: ChapterSection) -> int:
        order = {
            ChapterSection.FRONTMATTER: 0,
            ChapterSection.MAINMATTER: 1,
            ChapterSection.BACKMATTER: 2
        }
        return order[section]


