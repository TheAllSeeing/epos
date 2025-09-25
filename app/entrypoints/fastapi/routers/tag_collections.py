from typing import Sequence

from contextvars import ContextVar
from fastapi import Query, APIRouter

from app.business_logic.managers.tag_collection_manager import TagCollectionManager
from app.business_logic.user_authorization import UserAuthorization
from app.models.tag_collection import TagCollection, TagCollectionResource


class TagCollectionsRouter(APIRouter):
    def __init__(self, manager: TagCollectionManager, user_context: ContextVar):
        super().__init__()
        self._manager = manager
        self._user_context = user_context
        self._register_routes()

    def _register_routes(self):
        self.post("/")(self._create)
        self.get("/")(self._search)
        self.put("/{id_}/")(self._update)
        self.get("/{id_}/")(self._get)
        self.delete("/{id_}/")(self._delete)

    async def _create(self, payload: TagCollection, user_id: str) -> TagCollectionResource:
        return self._manager.create(user_id, payload, user_auth=self.auth_context)

    async def _update(self, id_: str, payload: TagCollection, user_id: str) -> TagCollectionResource:
        return self._manager.update(user_id, id_, payload, user_auth=self.auth_context)

    async def _get(self, id_: str, user_id: str) -> TagCollectionResource:
        return self._manager.get(user_id, id_, user_auth=self.auth_context)

    async def _delete(self, id_: str, user_id: str) -> TagCollectionResource:
        return self._manager.delete(user_id, id_, user_auth=self.auth_context)

    async def _search(
            self,
            user_id: str = None,
            *,
            name: str | None = None,
            include_deleted: bool = Query(False),
    ) -> Sequence[TagCollectionResource]:
        return self._manager.search(user_id, name=name, include_deleted=include_deleted, user_auth=self.auth_context)

    @property
    def auth_context(self):
        return UserAuthorization(self._user_context.get())
