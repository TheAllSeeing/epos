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
        self.put("/{id_}/")(self._update)
        self.get("/{id_}/")(self._get)
        self.delete("/{id_}/")(self._delete)
        self.get("/{id_}/chapters/")(self._get_chapters)
        self.put("/{id_}/chapters/")(self._update_chapters)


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
    ) -> Sequence[BookResource]:
        return self._manager.search(
            user_id, 
            title=title, 
            status=status, 
            tag=tag,
            author=author,
            include_deleted=include_deleted,
            user_auth=self._auth_context
        )

    async def _get_chapters(
            self,
            id_: str,
            user_id: str = None,
    ) -> Sequence[ChapterResource]:
        return self._manager.search_chapters(user_id, id_, user_auth=self._auth_context)

    async def _update_chapters(
        self,
        id_: str,
        user_id: str,
        chapters: list[Chapter]
    ) -> Sequence[ChapterResource]:
        return self._manager.update_chapters(
            user_id,
            id_,
            chapters,
            user_auth=self._auth_context
        )

    @property
    def _auth_context(self):
        return UserAuthorization(self._user_context.get())
