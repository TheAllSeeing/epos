from typing import Sequence

from fastapi import APIRouter, Depends, HTTPException, status, Query

from app.business_logic.managers.user_manager import UserManager
from app.models.user import UserResource, UserUpdate
from app.entrypoints.fastapi.auth.auth_service import get_current_user


class UsersManagementRouter(APIRouter):
    def __init__(self, manager: UserManager):
        super().__init__()
        self._manager = manager
        self._register_routes()

    def _register_routes(self):
        self.get("/")(self._search)
        self.get("/{id_}")(self._get)
        self.put("/{id_}")(self._update)
        self.delete("/{id_}")(self._delete)

    def _get_current_user(self, token_data) -> UserResource:
        """Get the current user from token data."""
        return self._manager.get_by_username(token_data.username)[0]

    def _ensure_admin(self, user: UserResource) -> None:
        """Ensure the user is an admin or raise an exception."""
        if user.role != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions"
            )

    def _ensure_self_or_admin(self, user: UserResource, resource_id: str) -> None:
        """Ensure the user is accessing their own resource or is an admin."""
        if resource_id != user.id and user.role != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions"
            )

    def _ensure_admin_for_role_change(self, user: UserResource, payload: UserUpdate) -> None:
        """Ensure the user is an admin if trying to change roles."""
        if payload.role is not None and user.role != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions to change role"
            )

    async def _get(self, id_: str, token_data = Depends(get_current_user)) -> UserResource:
        """Get a user by ID."""
        current_user = self._get_current_user(token_data)
        self._ensure_self_or_admin(current_user, id_)
        return self._manager.get(id_)

    async def _update(self, id_: str, payload: UserUpdate, token_data = Depends(get_current_user)) -> UserResource:
        """Update a user."""
        current_user = self._get_current_user(token_data)
        self._ensure_self_or_admin(current_user, id_)
        self._ensure_admin_for_role_change(current_user, payload)
        return self._manager.update(id_, payload)

    async def _delete(self, id_: str, token_data = Depends(get_current_user)) -> UserResource:
        """Delete a user."""
        current_user = self._get_current_user(token_data)
        self._ensure_admin(current_user)
        return self._manager.delete(id_)

    async def _search(
            self,
            include_deleted: bool = Query(False),
            token_data = Depends(get_current_user)
    ) -> Sequence[UserResource]:
        """Search for users."""
        current_user = self._get_current_user(token_data)
        self._ensure_admin(current_user)
        return self._manager.search(include_deleted=include_deleted)
