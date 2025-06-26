from fastapi import APIRouter, Depends, Request
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer

from app.business_logic.managers.auth_manager import AuthManager
from app.business_logic.managers.user_manager import UserManager
from app.models.auth import Token
from app.models.user import UserCreationRequest, UserResource
from app.entrypoints.fastapi.auth.current_user import CurrentUser

AuthRequirement = Depends(OAuth2PasswordBearer(tokenUrl="auth/token"))

class AuthRouter(APIRouter):
    def __init__(self, user_manager: UserManager, auth_manager: AuthManager = None):
        super().__init__()
        self._user_manager = user_manager
        self._auth_manager = auth_manager
        self._register_routes()

    def _register_routes(self):
        self.post("/token")(self._login)
        self.post("/register")(self._register)
        self.get("/me")(self._get_current_user)

    async def _login(self, form_data: OAuth2PasswordRequestForm = Depends()) -> Token:
        """Login and get an access token."""
        user = self._auth_manager.authenticate(form_data.username, form_data.password)
        return self._auth_manager.create_access_token(user)

    async def _register(self, user: UserCreationRequest) -> UserResource:
        """Register a new user."""
        return self._user_manager.create(user)

    async def _get_current_user(self, current_user: CurrentUser, auth_req: str = AuthRequirement) -> UserResource:
        """Get the current user."""
        return self._user_manager.get(current_user.id)
