from typing import Sequence

from fastapi import Query, APIRouter

from app.business_logic.managers.tag_collection_manager import TagCollectionManager
from app.models.tag_collection import TagCollection, TagCollectionResource


class TagCollectionsRouter(APIRouter):
    def __init__(self, manager: TagCollectionManager):
        super().__init__()
        self._manager = manager
        self._register_routes()

    def _register_routes(self):
        self.post("/")(self._create)
        self.get("/")(self._search)
        self.put("/{id_}")(self._update)
        self.get("/{id_}")(self._get)
        self.delete("/{id_}")(self._delete)

    async def _create(self, payload: TagCollection, user_id: str) -> TagCollectionResource:
        return self._manager.create(user_id, payload)

    async def _update(self, id_: str, payload: TagCollection, user_id: str) -> TagCollectionResource:
        return self._manager.update(user_id, id_, payload)

    async def _get(self, id_: str, user_id: str) -> TagCollectionResource:
        return self._manager.get(user_id, id_)

    async def _delete(self, id_: str, user_id: str) -> TagCollectionResource:
        return self._manager.delete(user_id, id_)

    async def _search(
            self,
            name: str | None = None,
            include_deleted: bool = Query(False),
            user_id: str = None,
    ) -> Sequence[TagCollectionResource]:
        # Note: The manager's search method doesn't use user_id, but it should
        # This is a bug in the original implementation
        return self._manager.search(name=name, include_deleted=include_deleted)
