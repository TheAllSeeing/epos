

from fastapi import FastAPI

from app.business_logic.managers.managers import Managers
from app.business_logic.exceptions import KnownException
from app.entrypoints.fastapi.auth.auth_middleware import AuthMiddleware
from app.entrypoints.fastapi.logging.log_middleware import RequestLoggingMiddleware
from app.entrypoints.fastapi.logging.lifespan import log_app_lifecycle
from app.entrypoints.fastapi.routers.auth import AuthRouter
from app.entrypoints.fastapi.routers.user_management import UsersManagementRouter
from app.entrypoints.fastapi.routers.user_resources import UserResourcesRouter
from app.entrypoints.fastapi.routers.users import UsersRouter
from app.entrypoints.fastapi.exception_handling.exception_handlers import known_exception_handler, unknown_exception_handler


class Librarian(FastAPI):
    def __init__(self, *, managers: Managers, title: str, version: str):
        super().__init__(
            title=title, 
            version=version,
            lifespan=lambda app: log_app_lifecycle(app)
        )


        users_managemement_router = UsersManagementRouter(managers.users)
        user_resources_router = UserResourcesRouter(managers)

        # Include the routers in the app
        self.include_router(AuthRouter(managers.users), prefix="/auth", tags=["Authentication"])
        self.include_router(UsersRouter(users_managemement_router, user_resources_router), prefix="/users")

        # Add exception handlers
        self._add_exception_handlers()

        # Add middlewares
        self.add_middleware(RequestLoggingMiddleware)  # Add request logging middleware first
        self.add_middleware(AuthMiddleware, user_manager=managers.users)

    def _add_exception_handlers(self):
        # Add handler for KnownException and its subclasses
        self.add_exception_handler(KnownException, known_exception_handler)

        # Add handler for all other exceptions
        self.add_exception_handler(Exception, unknown_exception_handler)
