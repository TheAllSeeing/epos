import uuid
from datetime import datetime
from typing import Optional, Sequence

from loguru import logger

from app.auth.user_authenticator.user_authenticator import UserAuthenticator
from app.business_logic.exceptions import ConflictException
from app.data_access.base.users import UsersDataAccess
from app.models.user import UserCreationRequest, UserUpdateRequest, UserResource



class UserManager:
    def __init__(self, data_access: UsersDataAccess, authenticator: UserAuthenticator):
        self._data_access = data_access
        self._authenticator = authenticator

    def create(self, user_creation_request: UserCreationRequest) -> UserResource:
        """Create a new user."""
        logger.debug(f"Creating new user", username=user_creation_request.username, email=user_creation_request.email)

        self._check_username_email_availability(user_creation_request.username, user_creation_request.email)
        user_resource = self._data_access.create(user_creation_request)
        logger.info(f"User created successfully", user_id=user_resource.id, username=user_resource.username)
        return user_resource

    def _check_username_email_availability(self, username: str, email: str) -> None:
        if self._data_access.search(username=username):
            raise ConflictException("Username already exists", conflict_field="username", conflict_value=username)

        if self._data_access.search(email=email):
            raise ConflictException("Email already exists", conflict_field="email", conflict_value=email)


    def _create_user_in_database(self, resource: UserResource, hashed_password: str) -> UserResource:
        return self._data_access.create(resource, hashed_password=hashed_password)

    def update(self, id_: str, user_update: UserUpdateRequest) -> UserResource:
        """Update an existing user."""
        logger.debug(f"Updating user", user_id=id_)

        existing = self._get_existing_user(id_)
        self._check_username_email_conflicts(user_update, existing)
        updated = self._create_updated_user_resource(existing, user_update)
        result = self._update_user_in_database(id_, updated)

        if user_update.password:
            result = self._update_user_password(id_, result, user_update.password)

        logger.info(f"User updated successfully", user_id=id_, username=result.username)
        return result

    def get(self, id_: str) -> UserResource:
        """Get a user by ID."""
        logger.debug(f"Getting user by ID", user_id=id_)
        user = self._data_access.get(id_)
        logger.info(f"Retrieved user by ID", user_id=id_, username=user.username)
        return user

    def get_by_username(self, username: str) -> Optional[UserResource]:
        """Get a user by username."""
        logger.debug(f"Getting user by username", username=username)
        result = self._data_access.get_by_username(username)
        if result:
            user, _ = result
            logger.info(f"Retrieved user by username", username=username, user_id=user.id)
            return user
        logger.info(f"User not found by username", username=username)
        return None

    def delete(self, id_: str) -> UserResource:
        """Delete a user."""
        logger.debug(f"Deleting user", user_id=id_)
        user = self._data_access.delete(id_)
        logger.info(f"User deleted", user_id=id_, username=user.username)
        return user

    def search(self, *, include_deleted: bool = False) -> Sequence[UserResource]:
        """Search for users."""
        logger.debug(f"Searching for users", include_deleted=include_deleted)
        users = self._data_access.search(include_deleted=include_deleted)
        logger.info(f"Found {len(users)} users", count=len(users), include_deleted=include_deleted)
        return users


    def _get_existing_user(self, id_: str) -> UserResource:
        existing = self._data_access.get(id_)
        logger.debug(f"Found existing user", user_id=id_, username=existing.username)
        return existing

    def _check_username_email_conflicts(self, user_update: UserUpdateRequest, existing: UserResource) -> None:
        if user_update.username and user_update.username != existing.username:
            if self._data_access.search(username=user_update.username):
                raise ConflictException("Username already exists", conflict_field="username", conflict_value=user_update.username)

        if user_update.email and user_update.email != existing.email:
            if self._data_access.search(email=user_update.email):
                raise ConflictException("Email already exists", conflict_field="email", conflict_value=user_update.email)

    @staticmethod
    def _create_updated_user_resource(existing: UserResource, user_update: UserUpdateRequest) -> UserResource:
        return UserResource(
            id=existing.id,
            username=user_update.username or existing.username,
            email=user_update.email or existing.email,
            role=user_update.role or existing.role,
            is_active=user_update.is_active if user_update.is_active is not None else existing.is_active,
            created_at=existing.created_at,
            updated_at=datetime.now()
        )

    def _update_user_in_database(self, id_: str, updated: UserResource) -> UserResource:
        return self._data_access.update(id_, updated)

    def _update_user_password(self, id_: str, user: UserResource, password: str) -> UserResource:
        logger.debug(f"Updating user password", user_id=id_)
        hashed_password = self._hash_password(password)
        return self._data_access.update(id_, user, hashed_password=hashed_password)

