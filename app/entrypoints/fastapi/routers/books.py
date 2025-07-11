from typing import Sequence

from contextvars import ContextVar
from fastapi import Query, HTTPException, APIRouter

from app.business_logic.managers.book_manager import BookManager
from app.business_logic.user_authorization import UserAuthorization
from app.models.book import Book, BookStatus, BookResource
from app.models.chapter import Chapter, ChapterResource


class BooksRouter(APIRouter):
    def __init__(self, manager: BookManager, user_context: ContextVar):
        super().__init__()
        self._manager = manager
        self._user_context = user_context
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
        return self._manager.create(user_id, payload, user_auth=self._auth_context)

    async def _update(self, id_: str, payload: Book, user_id: str) -> BookResource:
        return self._manager.update(user_id, id_, payload, user_auth=self._auth_context)

    async def _get(self, id_: str, user_id: str) -> BookResource:
        return self._manager.get(user_id, id_, user_auth=self._auth_context)

    async def _delete(self, id_: str, user_id: str) -> BookResource:
        return self._manager.delete(user_id, id_, user_auth=self._auth_context)

    async def _search(
            self,
            user_id: str,
            *,
            title: str | None = Query(None),
            status: BookStatus | None = Query(None),
            tag: str | None = Query(None),
            author: str | None = Query(None),
            include_deleted: bool = Query(False),
    ) -> Sequence[Book]:
        return self._manager.search(
            user_id, 
            title=title, 
            status=status, 
            tag=tag,
            author=author,
            include_deleted=include_deleted,
            user_auth=self._auth_context
        )

    # Chapter management endpoints
    async def _get_chapters(
            self,
            id_: str,
            include_deleted: bool = Query(False),
            user_id: str = None,
    ) -> Sequence[ChapterResource]:
        return self._manager.search_chapters(user_id, id_, user_auth=self._auth_context)

    async def _add_chapter(self, id_: str, chapter: Chapter, user_id: str) -> ChapterResource:
        try:
            return self._manager.add_chapter(user_id, id_, chapter, user_auth=self._auth_context)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))

    async def _remove_chapter(self, id_: str, chapter_id: str, user_id: str) -> ChapterResource:
        return self._manager.remove_chapter(user_id, id_, chapter_id, user_auth=self._auth_context)

    @property
    def _auth_context(self):
        return UserAuthorization(self._user_context.get())
