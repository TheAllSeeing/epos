from contextvars import ContextVar
from fastapi import Security
from fastapi.params import Depends
from fastapi.security import APIKeyHeader, HTTPBearer, HTTPAuthorizationCredentials
from fastapi.security.api_key import APIKeyBase

from app.business_logic.exceptions import AuthenticationException
from app.business_logic.managers.user_manager import UserManager
from app.models.user import UserResource


class HeaderTokenSecurityScheme:
    def __init__(self, user_manager: UserManager, user_context: ContextVar):

        # MUST BE ASYNC FOR CONTEXTVAR TO WORK
        async def validate_auth(access_token: HTTPAuthorizationCredentials = Depends(HTTPBearer())) -> UserResource:
            current_user =  user_manager.validate_auth(access_token.credentials)
            user_context.set(current_user)
            return current_user

        self.validate_auth = validate_auth