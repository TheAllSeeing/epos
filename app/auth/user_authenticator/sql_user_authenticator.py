from typing import Optional

from loguru import logger
from passlib.context import CryptContext

from app.business_logic.exceptions import AuthenticationException
from app.auth.user_authenticator.user_authenticator import UserAuthenticator
from app.data_access.base.users import UsersDataAccess
from app.models.user import UserResource


class SqlUserAuthenticator(UserAuthenticator):
    """SQL implementation of UserAuthenticator."""

    def __init__(self, data_access: UsersDataAccess, password_crypt_context: CryptContext):
        self._data_access = data_access
        self._pwd_context = password_crypt_context

    def authenticate(self, username: str, password: str) -> UserResource:
        """Authenticate a user with username and password."""
        logger.debug("Authenticating user", username=username)
        results = self._data_access.search(username=username)
        if not results:
            raise AuthenticationException("User not found", expected_auth_type="Bearer")
        if len(results) > 1:
            raise AuthenticationException("Multiple user for the id", expected_auth_type="Bearer")

        user = results[0]
        self._verify_password(password, user.hashed_password)

        logger.info("User authenticated successfully", username=username, user_id=user.id)
        return user


    def _verify_password(self, plain_password: str, hashed_password: str) -> None:
        """Verify that the provided password matches the hashed password."""
        logger.debug("Verifying password")
        result = self._pwd_context.verify(plain_password, hashed_password)
        if not result:
            raise AuthenticationException("Incorrect credentials", expected_auth_type="Bearer")
        logger.debug("Password verification successful")