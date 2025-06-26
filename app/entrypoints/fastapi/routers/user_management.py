from typing import Sequence

from fastapi import APIRouter, Depends, HTTPException, status, Query

from app.business_logic.managers.user_manager import UserManager
from app.models.auth import Token
from app.models.user import UserResource, UserUpdateRequest
from app.entrypoints.fastapi.auth.current_user import CurrentUser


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

    def _ensure_admin_for_role_change(self, user: UserResource, payload: UserUpdateRequest) -> None:
        """Ensure the user is an admin if trying to change roles."""
        if payload.role is not None and user.role != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions to change role"
            )

    async def _get(self, id_: str, current_user: CurrentUser) -> UserResource:
        """Get a user by ID."""
        self._ensure_self_or_admin(current_user, id_)
        return self._manager.get(id_)

    async def _update(self, id_: str, payload: UserUpdateRequest, current_user: CurrentUser) -> UserResource:
        """Update a user."""
        self._ensure_self_or_admin(current_user, id_)
        self._ensure_admin_for_role_change(current_user, payload)
        return self._manager.update(id_, payload)

    async def _delete(self, id_: str, current_user: CurrentUser) -> UserResource:
        """Delete a user."""
        self._ensure_admin(current_user)
        return self._manager.delete(id_)

    async def _search(
            self,
            current_user: CurrentUser,
            include_deleted: bool = Query(False),
    ) -> Sequence[UserResource]:
        """Search for users."""
        self._ensure_admin(current_user)
        return self._manager.search(include_deleted=include_deleted)
