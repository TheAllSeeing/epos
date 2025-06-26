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


    async def _get(self, id_: str, token_data = Depends(get_current_user)) -> UserResource:
        """Get a user by ID."""
        # Get the current user
        current_user = self._manager.get_by_username(token_data.username)[0]

        # Only allow admins to get other users
        if id_ != current_user.id and current_user.role != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions"
            )

        return self._manager.get(id_)

    async def _update(self, id_: str, payload: UserUpdate, token_data = Depends(get_current_user)) -> UserResource:
        """Update a user."""
        # Get the current user
        current_user = self._manager.get_by_username(token_data.username)[0]

        # Only allow users to update themselves or admins to update anyone
        if id_ != current_user.id and current_user.role != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions"
            )

        # Only allow admins to change roles
        if payload.role is not None and current_user.role != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions to change role"
            )

        return self._manager.update(id_, payload)

    async def _delete(self, id_: str, token_data = Depends(get_current_user)) -> UserResource:
        """Delete a user."""
        # Get the current user
        current_user = self._manager.get_by_username(token_data.username)[0]

        # Only allow admins to delete users
        if current_user.role != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions"
            )

        return self._manager.delete(id_)

    async def _search(
            self,
            include_deleted: bool = Query(False),
            token_data = Depends(get_current_user)
    ) -> Sequence[UserResource]:
        """Search for users."""
        # Get the current user
        current_user = self._manager.get_by_username(token_data.username)[0]

        # Only allow admins to search for users
        if current_user.role != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions"
            )

        return self._manager.search(include_deleted=include_deleted)
