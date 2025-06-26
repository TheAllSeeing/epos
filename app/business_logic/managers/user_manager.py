import uuid
from datetime import datetime, timedelta
from typing import Optional, Sequence

from loguru import logger

from app.data_access.base.users import UsersDataAccess
from app.models.auth import Token
from app.models.user import UserCreate, UserUpdate, UserResource
from app.entrypoints.fastapi.auth.auth_service import get_password_hash, verify_password, create_access_token


class UserManager:
    def __init__(self, data_access: UsersDataAccess):
        self._data_access = data_access

    def create(self, user: UserCreate) -> UserResource:
        """Create a new user."""
        logger.debug(f"Creating new user", username=user.username, email=user.email)

        self._check_username_email_availability(user.username, user.email)
        hashed_password = self._hash_password(user.password)
        resource = self._create_user_resource(user)
        db_user = self._create_user_in_database(resource, hashed_password)

        logger.info(f"User created successfully", user_id=db_user.id, username=db_user.username)
        return db_user

    def _check_username_email_availability(self, username: str, email: str) -> None:
        if self._data_access.get_by_username(username):
            from app.business_logic.exceptions import ConflictException
            raise ConflictException("Username already exists", conflict_field="username", conflict_value=username)

        if self._data_access.get_by_email(email):
            from app.business_logic.exceptions import ConflictException
            raise ConflictException("Email already exists", conflict_field="email", conflict_value=email)

    def _hash_password(self, password: str) -> str:
        return get_password_hash(password)

    def _create_user_resource(self, user: UserCreate) -> UserResource:
        return UserResource(
            id=str(uuid.uuid4()),
            username=user.username,
            email=user.email,
            role=user.role,
            is_active=user.is_active,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )

    def _create_user_in_database(self, resource: UserResource, hashed_password: str) -> UserResource:
        return self._data_access.create(resource, hashed_password=hashed_password)

    def update(self, id_: str, user_update: UserUpdate) -> UserResource:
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

    def authenticate(self, username: str, password: str) -> UserResource:
        """Authenticate a user."""
        logger.debug(f"Authenticating user", username=username)
        result = self._data_access.get_by_username(username)
        if not result:
            from app.business_logic.exceptions import AuthenticationException
            raise AuthenticationException("User not found", expected_auth_type="password")

        user, hashed_password = result
        self._verify_user_password(password, hashed_password)

        logger.info(f"User authenticated successfully", username=username, user_id=user.id)
        return user

    def _get_existing_user(self, id_: str) -> UserResource:
        existing = self._data_access.get(id_)
        logger.debug(f"Found existing user", user_id=id_, username=existing.username)
        return existing

    def _check_username_email_conflicts(self, user_update: UserUpdate, existing: UserResource) -> None:
        if user_update.username and user_update.username != existing.username:
            if self._data_access.get_by_username(user_update.username):
                from app.business_logic.exceptions import ConflictException
                raise ConflictException("Username already exists", conflict_field="username", conflict_value=user_update.username)

        if user_update.email and user_update.email != existing.email:
            if self._data_access.get_by_email(user_update.email):
                from app.business_logic.exceptions import ConflictException
                raise ConflictException("Email already exists", conflict_field="email", conflict_value=user_update.email)

    def _create_updated_user_resource(self, existing: UserResource, user_update: UserUpdate) -> UserResource:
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

    def _verify_user_password(self, password: str, hashed_password: str) -> None:
        """Verify that the provided password matches the hashed password."""
        verify_password(password, hashed_password)

    def create_access_token(self, user: UserResource, expires_delta: Optional[timedelta] = None) -> Token:
        """Create an access token for a user."""
        logger.debug(f"Creating access token for user", username=user.username, user_id=user.id)
        data = {"sub": user.username}
        token = create_access_token(data, expires_delta)
        logger.info(f"Access token created for user", username=user.username, user_id=user.id)
        return Token(access_token=token, token_type="bearer")
