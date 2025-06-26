from fastapi import Request, status
from fastapi.responses import JSONResponse
from jose import JWTError, jwt
from starlette.middleware.base import BaseHTTPMiddleware
from loguru import logger

from app.business_logic.exceptions import AuthenticationException
from app.business_logic.managers.user_manager import UserManager
from app.entrypoints.fastapi.auth.auth_service import SECRET_KEY, ALGORITHM

AUTH_TYPE = 'Bearer'

class AuthMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, user_manager: UserManager):
        super().__init__(app)
        self.user_manager = user_manager
        # Paths that don't require authentication
        self.public_paths = [
            "/auth/token",
            "/auth/register",
            "/docs",
            "/openapi.json",
            "/redoc"
        ]

    async def dispatch(self, request: Request, call_next):
        # Skip authentication for public paths
        if any(request.url.path.startswith(path) for path in self.public_paths):
            logger.debug(f"Skipping authentication for public path", path=request.url.path)
            return await call_next(request)

        # Get the authorization header
        authorization = request.headers.get("Authorization")
        if not authorization:
            raise AuthenticationException(f"Authorization header not found", expected_auth_type=AUTH_TYPE)

        # Extract the token
        try:
            scheme, token = authorization.split()
            if scheme.lower() != "bearer":
                raise AuthenticationException(f"Invalid authorization scheme", expected_auth_type=AUTH_TYPE)
        except ValueError:
            raise AuthenticationException(f"Invalid token format", expected_auth_type=AUTH_TYPE)

        # Validate the token
        try:
            logger.debug(f"Validating JWT token", path=request.url.path)
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            username = payload.get("sub")
            if username is None:
                raise AuthenticationException('Received invalid auth token (no username)', expected_auth_type=AUTH_TYPE)
            logger.debug(f"JWT token validated successfully", path=request.url.path, username=username)
        except JWTError as e:
            raise AuthenticationException('Received invalid auth token (JWT Error)', expected_auth_type=AUTH_TYPE)

        # Get the user
        logger.debug(f"Getting user by username", username=username)
        user_result = self.user_manager.get_by_username(username)
        if not user_result:
            raise AuthenticationException('User not found', expected_auth_type=AUTH_TYPE)

        user, _ = user_result
        if not user.is_active:
            raise AuthenticationException('User is inactive', expected_auth_type=AUTH_TYPE)

        # Store the user in request.state
        request.state.user = user
        request.state.user_id = user.id
        logger.info(f"User authenticated successfully", path=request.url.path, username=username, user_id=user.id)

        # Continue processing the request
        return await call_next(request)
