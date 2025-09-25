from typing import Sequence

from loguru import logger

from app.business_logic.exceptions import ConflictException
from app.business_logic.user_authorization import UserAuthorization
from app.models.user import UserCreationRequest, UserUpdateRequest, UserResource
from app.ports.data_access.base.users import UsersDataAccess
from app.ports.security_provider.security_provider import SecurityProvider


class UserManager:
    def __init__(self, data_access: UsersDataAccess, security_provider: SecurityProvider):
        self._data_access = data_access
        self._security_provider = security_provider

    def create(self, user_creation_request: UserCreationRequest, *, user_auth: UserAuthorization) -> UserResource:
        logger.debug(f"Creating new user", username=user_creation_request.username, email=user_creation_request.email)
        user_auth.validate_allowed_create_users()
        self._validate_unique_user_refs(user_creation_request.email)
        user_resource = self._data_access.create(user_creation_request)
        logger.info(f"User created successfully", user_id=user_resource.id, username=user_resource.username)
        return user_resource

    def update(self, id_: str, user_update_request: UserUpdateRequest, *, user_auth: UserAuthorization) -> UserResource:
        """Update an existing user."""
        logger.debug(f"Updating user", user_id=id_)
        user_auth.validate_allowed_target_user(id_)
        existing = self._get_existing_user(id_)
        self._check_user_conflicts(user_update_request, existing)
        result = self._data_access.update(id_, user_update_request)
        logger.info(f"User updated successfully", user_id=id_, username=result.username)
        return result

    def get(self, id_: str, *, user_auth: UserAuthorization) -> UserResource:
        """Get a user by ID."""
        logger.debug(f"Getting user by ID", user_id=id_)
        user_auth.validate_allowed_target_user(id_)
        user = self._data_access.get(id_)
        logger.info(f"Retrieved user by ID", user_id=id_, username=user.username)
        return user

    def delete(self, id_: str, *, user_auth: UserAuthorization) -> UserResource:
        """Delete a user."""
        logger.debug(f"Deleting user", user_id=id_)
        user = self._data_access.delete(id_)
        logger.info(f"User deleted", user_id=id_, username=user.username)
        return user

    def search(self, *, display_name: str | None = None, email: str | None = None, user_auth: UserAuthorization) -> \
            Sequence[UserResource]:
        """Search for users."""
        user_auth.validate_allowed_search_users()
        logger.debug(f"Searching for users")
        users = self._data_access.search(display_name=display_name, email=email)
        logger.info(f"Searched users", count=len(users))
        return users

    def validate_auth(self, access_token: str) -> UserResource:
        return self._security_provider.validate_auth(access_token)

    def _validate_unique_user_refs(self, email: str) -> None:
        if self._data_access.search(email=email):
            raise ConflictException("Email already exists", conflict_field="email", conflict_value=email)

    def _get_existing_user(self, id_: str) -> UserResource:
        existing = self._data_access.get(id_)
        logger.debug(f"Found existing user", user_id=id_, username=existing.username)
        return existing

    def _check_user_conflicts(self, user_update: UserUpdateRequest, existing: UserResource) -> None:
        if user_update.email and user_update.email != existing.email:
            if self._data_access.search(email=user_update.email):
                raise ConflictException("Email already exists", conflict_field="email",
                                        conflict_value=user_update.email)
