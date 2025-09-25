from contextvars import ContextVar

from fastapi import FastAPI, APIRouter
from fastapi.exceptions import RequestValidationError
from fastapi.params import Depends
from starlette.exceptions import HTTPException
from starlette.middleware.cors import CORSMiddleware
from starlette.routing import NoMatchFound

from app.business_logic.exceptions import KnownException
from app.business_logic.managers.managers import Managers
from app.entrypoints.fastapi.exception_handling.exception_handlers import handle_known_exceptions, \
    handle_unknown_exceptions, handle_request_validation_exception, handle_http_exception, handle_nonexisting_route
from app.entrypoints.fastapi.logging.lifespan import log_app_lifecycle
from app.entrypoints.fastapi.logging.log_middleware import RequestLoggingMiddleware
from app.entrypoints.fastapi.routers.default import DefaultRouter
from app.entrypoints.fastapi.routers.preset_tag_collections import PresetTagCollectionsRouter
from app.entrypoints.fastapi.routers.preset_tags import PresetTagsRouter
from app.entrypoints.fastapi.routers.presets import PresetsRouter
from app.entrypoints.fastapi.routers.public_books import PublicBooksRouter
from app.entrypoints.fastapi.routers.user_management import UsersManagementRouter
from app.entrypoints.fastapi.routers.user_resources import UserResourcesRouter
from app.entrypoints.fastapi.routers.users import UsersRouter
from app.entrypoints.fastapi.security_scheme import HeaderTokenSecurityScheme
from app.ports.metrics.publisher.metric_publisher import MetricPublisher


class AppRouter(APIRouter):
    def __init__(self, *, users_router: UsersRouter, presets_router: PresetsRouter,
                 public_books_router: PublicBooksRouter,
                 security_scheme: HeaderTokenSecurityScheme):
        super().__init__(dependencies=[Depends(security_scheme.validate_auth)])
        self.include_router(users_router, prefix="/users")
        self.include_router(presets_router, prefix="/presets")
        self.include_router(public_books_router, prefix="/public-books")


class Librarian(FastAPI):
    def __init__(self, *, managers: Managers, metric_publisher: MetricPublisher,
                 user_context: ContextVar, title: str, version: str):
        super().__init__(
            title=title,
            version=version,
            lifespan=lambda app: log_app_lifecycle(app),
        )

        self.include_router(
            AppRouter(
                users_router=UsersRouter(
                    UsersManagementRouter(managers.users, user_context),
                    UserResourcesRouter(managers, user_context)
                ),
                presets_router=PresetsRouter(
                    PresetTagsRouter(managers.preset_tags, user_context),
                    PresetTagCollectionsRouter(managers.preset_tag_collections, user_context)
                ),
                public_books_router=PublicBooksRouter(managers.public_books),
                security_scheme=HeaderTokenSecurityScheme(managers.users, user_context)
            )
        )
        self.include_router(DefaultRouter(), include_in_schema=False)

        self.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],  # accept requests from any domain
            allow_methods=["*"],  # accept any HTTP method (GET, POST, etc.)
            allow_headers=["*"],  # accept any custom headers
            allow_credentials=True,  # include cookies / auth headers if you really need them
        )

        self.add_middleware(RequestLoggingMiddleware, metric_publisher=metric_publisher)

        self.add_exception_handler(KnownException, handle_known_exceptions)
        self.add_exception_handler(RequestValidationError, handle_request_validation_exception)
        self.add_exception_handler(HTTPException, handle_http_exception)
        self.add_exception_handler(Exception, handle_unknown_exceptions)
