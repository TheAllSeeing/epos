from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from app.business_logic.managers.user_manager import UserManager
from app.models.auth import Token
from app.models.user import UserCreate, UserResource
from app.entrypoints.fastapi.auth.auth_service import get_current_user


class AuthRouter(APIRouter):
    def __init__(self, user_manager: UserManager):
        super().__init__()
        self._user_manager = user_manager
        self._register_routes()

    def _register_routes(self):
        self.post("/token")(self._login)
        self.post("/register")(self._register)
        self.get("/me")(self._get_current_user)

    async def _login(self, form_data: OAuth2PasswordRequestForm = Depends()) -> Token:
        """Login and get an access token."""
        try:
            user = self._user_manager.authenticate(form_data.username, form_data.password)
            return self._user_manager.create_access_token(user)
        except Exception as e:
            from app.business_logic.exceptions import AuthenticationException
            if isinstance(e, AuthenticationException):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Incorrect username or password",
                    headers={"WWW-Authenticate": "Bearer"},
                )
            raise

    async def _register(self, user: UserCreate) -> UserResource:
        """Register a new user."""
        return self._user_manager.create(user)

    async def _get_current_user(self, token_data = Depends(get_current_user)) -> UserResource:
        """Get the current user."""
        user = self._user_manager.get_by_username(token_data.username)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return user[0]  # Return just the user resource, not the tuple with password
