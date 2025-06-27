from fastapi import FastAPI

from app.business_logic.exceptions import KnownException, AuthenticationException
from app.business_logic.managers.managers import Managers
from app.entrypoints.fastapi.auth.auth_middleware import AuthMiddleware
from app.entrypoints.fastapi.exception_handling.exception_handlers import known_exception_handler, \
    unknown_exception_handler, handle_authentication_error
from app.entrypoints.fastapi.logging.lifespan import log_app_lifecycle
from app.entrypoints.fastapi.logging.log_middleware import RequestLoggingMiddleware
from app.entrypoints.fastapi.routers.auth import AuthRouter, AuthRequirement
from app.entrypoints.fastapi.routers.public_books import PublicBooksRouter
from app.entrypoints.fastapi.routers.user_management import UsersManagementRouter
from app.entrypoints.fastapi.routers.user_resources import UserResourcesRouter
from app.entrypoints.fastapi.routers.users import UsersRouter
from app.metrics.publisher.metric_publisher import MetricPublisher


class Librarian(FastAPI):
    def __init__(self, *, managers: Managers, metric_publisher: MetricPublisher, title: str, version: str):
        super().__init__(
            title=title,
            version=version,
            lifespan=lambda app: log_app_lifecycle(app),
        )

        users_managemement_router = UsersManagementRouter(managers.users)
        user_resources_router = UserResourcesRouter(managers)

        self.include_router(UsersRouter(users_managemement_router, user_resources_router), prefix="/users",
                            dependencies=[AuthRequirement])

        self.include_router(AuthRouter(managers.users, managers.auth), prefix="/auth", tags=["Authentication"])
        self.include_router(PublicBooksRouter(managers.public_books), prefix="/public_books", tags=["Public Books"],
                            dependencies=[AuthRequirement])
        self.add_middleware(AuthMiddleware, auth_manager=managers.auth,
                            exception_handlers={AuthenticationException: handle_authentication_error,
                                                KnownException: known_exception_handler})

        self.add_middleware(RequestLoggingMiddleware, metric_publisher=metric_publisher)

        self.add_exception_handler(KnownException, known_exception_handler)
        self.add_exception_handler(Exception, unknown_exception_handler)
