from datetime import datetime
from typing import Sequence

from app.ports.data_access.base.users import UsersDataAccess
from app.models.user import UserResource, UserUpdateRequest, UserCreationRequest
from app.utils.stack_auth_client.client import StackAuthClient
from app.utils.stack_auth_client.models import StackAuthUser, StackAuthUserCreationRequest


class StackAuthUsersDataAccess(UsersDataAccess):
    def __init__(self, stack_auth_client: StackAuthClient):
        self._stack_auth_client = stack_auth_client

    def search(self, *, display_name: str = None, email: str = None) -> Sequence[UserResource]:
        results = []
        if display_name:
            results = self._stack_auth_client.search_users(query=display_name).items
        if email:
            results += self._stack_auth_client.search_users(query=email).items

        if not email and not display_name:
            results = self._stack_auth_client.search_users().items

        return [self._convert_stack_auth_user(user) for user in results]

    def create(self, user_creation_request: UserCreationRequest) -> UserResource:
        self._stack_auth_client.create_user(StackAuthUserCreationRequest(
            display_name=user_creation_request.display_name,
        ))

    def update(self, id_: str, user_update_request: UserUpdateRequest) -> UserResource:
        pass

    def get(self, id_: str) -> UserResource:
        pass

    def delete(self, id_: str) -> UserResource:
        pass

    def _convert_stack_auth_user(self, stack_auth_user: StackAuthUser) -> UserResource:
        return UserResource(
            id=stack_auth_user.id,
            email=stack_auth_user.primary_email,
            role=stack_auth_user.server_metadata.role,
            display_name=stack_auth_user.display_name,
            last_login_date=datetime.fromtimestamp(stack_auth_user.last_active_at_millis // 1000),
            sign_up_date=datetime.fromtimestamp(stack_auth_user.signed_up_at_millis // 1000),
        )
