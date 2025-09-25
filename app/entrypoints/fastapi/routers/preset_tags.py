from typing import Sequence
from contextvars import ContextVar
from fastapi import APIRouter, status
from fastapi.params import Body

from app.business_logic.managers.preset_tags_manager import PresetTagsManager
from app.business_logic.user_authorization import UserAuthorization
from app.entrypoints.fastapi.models import PresetTagUserAdditionRequest
from app.models.tag import Tag, TagResource

class PresetTagsRouter(APIRouter):
    def __init__(self, manager: PresetTagsManager, user_context: ContextVar):
        super().__init__(tags=["Preset Tags"])
        self._manager = manager
        self._user_context = user_context
        self._register_routes()

    def _register_routes(self):
        self.get("/")(self._search)
        self.post("/", status_code=status.HTTP_201_CREATED)(self._create)
        self.get("/{preset_id}/")(self._get)
        self.put("/{preset_id}/")(self._update)
        self.delete("/{preset_id}/")(self._delete)
        self.post("/{preset_id}/add/{user_id}/", status_code=status.HTTP_204_NO_CONTENT)(self._add)

    async def _search(self, name: str = None, collection_id: str = None, include_deleted: bool = False) -> Sequence[TagResource]:
        return self._manager.search(name=name, collection_id=collection_id, include_deleted=include_deleted)

    async def _create(self, payload: Tag) -> TagResource:
        return self._manager.create(payload, user_auth=self.auth_context)

    async def _get(self, preset_id: str) -> TagResource:
        return self._manager.get(preset_id)

    async def _update(self, preset_id: str, payload: Tag) -> TagResource:
        return self._manager.update(preset_id, payload, user_auth=self.auth_context)

    async def _delete(self, preset_id: str) -> TagResource:
        return self._manager.delete(preset_id, user_auth=self.auth_context)

    async def _add(self, preset_id: str, user_id: str, request: PresetTagUserAdditionRequest = Body(None)):
        self._manager.add_to_user(preset_id, user_id, collection_id=request.collection_id, user_auth=self.auth_context)

    @property
    def auth_context(self):
        return UserAuthorization(self._user_context.get())
