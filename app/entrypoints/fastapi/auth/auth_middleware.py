from typing import Callable, Dict, Awaitable

from fastapi import Request, status
from fastapi.responses import JSONResponse
from jose import JWTError, jwt
from starlette.middleware.base import BaseHTTPMiddleware
from loguru import logger

from app.business_logic.exceptions import AuthenticationException
from app.business_logic.managers.user_manager import UserManager
from app.entrypoints.fastapi.auth.auth_service import SECRET_KEY, ALGORITHM

AUTH_TYPE = 'Bearer'
type ExceptionHandler[T: Exception] = Callable[[Request, T], Awaitable[JSONResponse]]
type ExceptionHandlerMap[T: Exception] = Dict[type[T], ExceptionHandler[T]]

class AuthMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, user_manager: UserManager, exception_handlers: ExceptionHandlerMap):
        super().__init__(app)
        self._user_manager = user_manager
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
            username = self._validate_token(token, request)
            user = self._get_and_validate_user(username)
            self._store_user_in_request(request, user, username)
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

    @staticmethod
    def _validate_token(token: str, request: Request) -> str:
        try:
            logger.debug(f"Validating JWT token", path=request.url.path)
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            username = payload.get("sub")
            if username is None:
                raise AuthenticationException('Received invalid auth token (no username)', expected_auth_type=AUTH_TYPE)
            logger.debug(f"JWT token validated successfully", path=request.url.path, username=username)
            return username
        except JWTError as e:
            raise AuthenticationException('Received invalid auth token (JWT Error)', expected_auth_type=AUTH_TYPE)

    def _get_and_validate_user(self, username: str):
        logger.debug(f"Getting user by username", username=username)
        user_result = self._user_manager.get_by_username(username)
        if not user_result:
            raise AuthenticationException('User not found', expected_auth_type=AUTH_TYPE)

        user, _ = user_result
        if not user.is_active:
            raise AuthenticationException('User is inactive', expected_auth_type=AUTH_TYPE)
        return user

    @staticmethod
    def _store_user_in_request(request: Request, user, username: str):
        request.state.user = user
        request.state.user_id = user.id
        logger.info(f"User authenticated successfully", path=request.url.path, username=username, user_id=user.id)
