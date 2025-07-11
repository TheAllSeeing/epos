from contextvars import ContextVar

from fastapi import FastAPI
from fastapi.params import Depends
from starlette.middleware.cors import CORSMiddleware

from app.business_logic.exceptions import KnownException
from app.business_logic.managers.managers import Managers
from app.entrypoints.fastapi.consts import AUTHORIAZATION_HEADER_NAME
from app.entrypoints.fastapi.exception_handling.exception_handlers import known_exception_handler, \
    unknown_exception_handler
from app.entrypoints.fastapi.logging.lifespan import log_app_lifecycle
from app.entrypoints.fastapi.logging.log_middleware import RequestLoggingMiddleware
from app.entrypoints.fastapi.routers.public_books import PublicBooksRouter
from app.entrypoints.fastapi.routers.user_management import UsersManagementRouter
from app.entrypoints.fastapi.routers.user_resources import UserResourcesRouter
from app.entrypoints.fastapi.routers.users import UsersRouter
from app.entrypoints.fastapi.security_scheme import HeaderTokenSecurityScheme
from app.ports.metrics.publisher.metric_publisher import MetricPublisher


class Librarian(FastAPI):
    def __init__(self, *, managers: Managers, metric_publisher: MetricPublisher,
                 user_context: ContextVar, title: str, version: str):
        security_scheme = HeaderTokenSecurityScheme(managers.users, user_context)
        super().__init__(
            title=title,
            version=version,
            lifespan=lambda app: log_app_lifecycle(app),
            dependencies=[Depends(security_scheme.validate_auth)]
        )

        users_management_router = UsersManagementRouter(managers.users, user_context)
        user_resources_router = UserResourcesRouter(managers, user_context)

        self.include_router(UsersRouter(users_management_router, user_resources_router), prefix="/users")
        self.include_router(PublicBooksRouter(managers.public_books), prefix="/public_books", tags=["Public Books"])

        self.add_middleware(RequestLoggingMiddleware, metric_publisher=metric_publisher)
        self.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],  # accept requests from any domain
            allow_methods=["*"],  # accept any HTTP method (GET, POST, etc.)
            allow_headers=["*"],  # accept any custom headers
            allow_credentials=True,  # include cookies / auth headers if you really need them
        )

        self.add_exception_handler(KnownException, known_exception_handler)
        self.add_exception_handler(Exception, unknown_exception_handler)
