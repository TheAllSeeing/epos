from typing import Callable, Dict, Awaitable

from fastapi import Request, status
from fastapi.responses import JSONResponse
from jose import JWTError, jwt
from starlette.middleware.base import BaseHTTPMiddleware
from loguru import logger

from app.business_logic.exceptions import AuthenticationException
from app.business_logic.managers.auth_manager import AuthManager
from app.models.user import UserAuthData

AUTH_TYPE = 'Bearer'
type ExceptionHandler[T: Exception] = Callable[[Request, T], Awaitable[JSONResponse]]
type ExceptionHandlerMap[T: Exception] = Dict[type[T], ExceptionHandler[T]]


class AuthMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, auth_manager: AuthManager, exception_handlers: ExceptionHandlerMap):
        super().__init__(app)
        self._auth_manager = auth_manager
        self._exception_handlers = exception_handlers
        self.public_paths = [
            "/auth/token",
            "/auth/register",
            "/docs",
            "/openapi.json",
            "/redoc"
        ]

    async def dispatch(self, request: Request, call_next):
        if self._is_public_path(request):
            return await call_next(request)

        try:
            authorization = self._get_authorization_header(request)
            token = self._extract_token(authorization)
            user_auth = self._validate_token(token, request)
            request.state.user = user_auth
            logger.info(f"User authenticated successfully", path=request.url.path, user_id=user_auth.id)
        except Exception as e:
            for exception_type, handler in self._exception_handlers.items():
                if isinstance(e, exception_type):
                    return await handler(request, e)
            raise e

        return await call_next(request)

    def _is_public_path(self, request: Request) -> bool:
        if any(request.url.path.startswith(path) for path in self.public_paths):
            logger.debug(f"Skipping authentication for public path", path=request.url.path)
            return True
        return False

    @staticmethod
    def _get_authorization_header(request: Request) -> str:
        authorization = request.headers.get("Authorization")
        if not authorization:
            raise AuthenticationException(f"Authorization header not found", expected_auth_type=AUTH_TYPE)
        return authorization

    @staticmethod
    def _extract_token(authorization: str) -> str:
        try:
            scheme, token = authorization.split()
            if scheme.lower() != "bearer":
                raise AuthenticationException(f"Invalid authorization scheme", expected_auth_type=AUTH_TYPE)
            return token
        except ValueError:
            raise AuthenticationException(f"Invalid token format", expected_auth_type=AUTH_TYPE)

    def _validate_token(self, token: str, request: Request) -> UserAuthData:
        user_auth_data = self._auth_manager.validate_token(token)
        logger.debug(f"JWT token validated successfully", path=request.url.path)
        return user_auth_data

