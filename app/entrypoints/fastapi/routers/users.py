from typing import Annotated

from fastapi import APIRouter, HTTPException
from fastapi.params import Path, Depends
from starlette.requests import Request

from app.business_logic.exceptions import UnauthorizedAccessException
from app.models.user import UserRole
from app.entrypoints.fastapi.routers.user_resources import UserResourcesRouter
from app.entrypoints.fastapi.routers.user_management import UsersManagementRouter


class UsersRouter(APIRouter):
    def __init__(self,
                 users_auth_router: UsersManagementRouter,
                 user_resources_router: UserResourcesRouter, ):
        super().__init__()
        self.include_router(users_auth_router, prefix="", tags=["Users"])
        self.include_router(user_resources_router, prefix="/{user_id}", dependencies=[Depends(self._validate_allowed_operation)])



    def _validate_allowed_operation(self, user_id: Annotated[str, Path()], request: Request):
        if request.state.user.id != user_id and request.state.user.role is not UserRole.ADMIN:
            raise UnauthorizedAccessException("You may not view resource that you do not own",
                                              current_user=request.state.user.id, target_user=user_id)
