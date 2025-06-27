from typing import Sequence

from fastapi import Query, HTTPException, APIRouter

from app.business_logic.managers.book_manager import BookManager
from app.models.book import Book, BookStatus, BookResource
from app.models.chapter import Chapter, ChapterResource


class BooksRouter(APIRouter):
    def __init__(self, manager: BookManager):
        super().__init__()
        self._manager = manager
        self._register_routes()

    def _register_routes(self):
        self.post("/")(self._create)
        self.get("/",)(self._search)
        self.put("/{id_}")(self._update)
        self.get("/{id_}")(self._get)
        self.delete("/{id_}")(self._delete)
        self.get("/{id_}/chapters")(self._get_chapters)
        self.post("/{id_}/chapters")(self._add_chapter)
        self.delete("/{id_}/chapters/{chapter_id}")(self._remove_chapter)

    async def _create(self, payload: Book, user_id: str) -> BookResource:
        return self._manager.create(user_id, payload)

    async def _update(self, id_: str, payload: Book, user_id: str) -> BookResource:
        return self._manager.update(user_id, id_, payload)

    async def _get(self, id_: str, user_id: str) -> BookResource:
        return self._manager.get(user_id, id_)

    async def _delete(self, id_: str, user_id: str) -> BookResource:
        return self._manager.delete(user_id, id_)

    async def _search(
            self,
            title: str | None = None,
            status: BookStatus | None = Query(None),
            include_deleted: bool = Query(False),
            user_id: str = None,
    ) -> Sequence[Book]:
        # Note: The manager's search method doesn't use user_id, but it should
        # This is a bug in the original implementation
        return self._manager.search(title=title, status=status, include_deleted=include_deleted)

    # Chapter management endpoints
    async def _get_chapters(
            self,
            id_: str,
            include_deleted: bool = Query(False),
            user_id: str = None,
    ) -> Sequence[ChapterResource]:
        return self._manager.get_chapters(user_id, id_)

    async def _add_chapter(self, id_: str, chapter: Chapter, user_id: str) -> ChapterResource:
        try:
            return self._manager.add_chapter(user_id, id_, chapter)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))

    async def _remove_chapter(self, id_: str, chapter_id: str, user_id: str) -> ChapterResource:
        return self._manager.remove_chapter(user_id, id_, chapter_id)
