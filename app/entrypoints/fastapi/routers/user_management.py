from contextvars import ContextVar
from typing import Sequence

from fastapi import APIRouter, Query

from app.business_logic.managers.user_manager import UserManager
from app.business_logic.user_authorization import UserAuthorization
from app.models.user import UserResource, UserUpdateRequest


class UsersManagementRouter(APIRouter):
    def __init__(self, manager: UserManager, user_context: ContextVar):
        super().__init__()
        self._manager = manager
        self._user_context = user_context
        self._register_routes()

    def _register_routes(self):
        self.get("/")(self._search)
        self.get("/{id_}/")(self._get)
        self.put("/{id_}/")(self._update)
        self.delete("/{id_}/")(self._delete)

    async def _get(self, id_: str) -> UserResource:
        """Get a user by ID."""
        return self._manager.get(id_, user_auth=self.auth_context)

    async def _update(self, id_: str, payload: UserUpdateRequest) -> UserResource:
        """Update a user."""
        return self._manager.update(id_, payload, user_auth=self.auth_context)

    async def _delete(self, id_: str) -> UserResource:
        """Delete a user."""
        return self._manager.delete(id_, user_auth=self.auth_context)

    async def _search(
            self,
            display_name: str = Query(None),
            email: str = Query(None),
    ) -> Sequence[UserResource]:
        """Search for users."""
        return self._manager.search(email=email, display_name=display_name, user_auth=self.auth_context)

    @property
    def auth_context(self):
        return UserAuthorization(self._user_context.get())
