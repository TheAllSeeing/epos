from fastapi import APIRouter

from app.entrypoints.fastapi.routers.user_management import UsersManagementRouter
from app.entrypoints.fastapi.routers.user_resources import UserResourcesRouter


class UsersRouter(APIRouter):
    def __init__(self,
                 users_auth_router: UsersManagementRouter,
                 user_resources_router: UserResourcesRouter):
        super().__init__()
        self.include_router(users_auth_router, prefix="", tags=["Users"])
        self.include_router(user_resources_router, prefix="/{user_id}")
