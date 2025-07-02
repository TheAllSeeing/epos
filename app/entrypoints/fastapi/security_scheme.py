from contextvars import ContextVar
from fastapi import Security
from fastapi.params import Depends
from fastapi.security import APIKeyHeader
from fastapi.security.api_key import APIKeyBase

from app.business_logic.exceptions import AuthenticationException
from app.business_logic.managers.user_manager import UserManager
from app.models.user import UserResource


class HeaderTokenSecurityScheme:
    def __init__(self, user_manager: UserManager, user_context: ContextVar, api_key_header_name: str):

        api_key_scheme = APIKeyHeader(name=api_key_header_name, auto_error=False)

        # MUST BE ASYNC FOR CONTEXTVAR TO WORK
        async def validate_auth(access_token: str | None = Security(api_key_scheme)) -> UserResource:
            if not access_token:
                raise AuthenticationException('You must pass in a valid access token')
            current_user =  user_manager.validate_auth(access_token)
            user_context.set(current_user)
            return current_user

        self.validate_auth = validate_auth