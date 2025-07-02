from datetime import datetime
from typing import Callable

from fastapi.params import Security, Depends
from fastapi.security import APIKeyHeader

from app.entrypoints.fastapi.security_handler.security_provider.security_provider import SecurityProvider
from app.stack_auth_client.client import StackAuthClient
from app.models.user import UserResource, UserRole


class StackAuthSecurityProvider(SecurityProvider):
    def __init__(self, stack_auth_client: StackAuthClient):
        self._stack_auth_client = stack_auth_client

    def get_current_user(self, access_token: str) -> UserResource:
        stack_auth_user = self._stack_auth_client.get_self(access_token)
        return UserResource(
            id=stack_auth_user.id,
            role=stack_auth_user.server_metadata.role if stack_auth_user.server_metadata else UserRole.USER,
            display_name=stack_auth_user.display_name,
            email=stack_auth_user.primary_email,
            sign_up_date=datetime.fromtimestamp(stack_auth_user.signed_up_at_millis // 1000),
            last_login_date=datetime.fromtimestamp(stack_auth_user.last_active_at_millis // 1000)
        )

