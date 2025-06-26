from datetime import timedelta
from typing import Optional

from loguru import logger

from app.auth.user_authenticator.user_authenticator import UserAuthenticator
from app.auth.user_tokenizer.user_tokenizer import UserTokenizer
from app.models.auth import Token
from app.models.user import UserResource, UserAuthData


class AuthManager:
    """Manager for authentication-related operations."""

    def __init__(self, authenticator: UserAuthenticator, tokenizer: UserTokenizer):
        self._authenticator = authenticator
        self._tokenizer = tokenizer

    def authenticate(self, username: str, password: str) -> UserResource:
        """Authenticate a user with username and password."""
        logger.debug("Authenticating user in AuthManager", username=username)
        user = self._authenticator.authenticate(username, password)
        logger.info("User authenticated in AuthManager", username=username, user_id=user.id)
        return user

    def create_access_token(self, user: UserResource, expires_delta: Optional[timedelta] = None) -> Token:
        """Create an access token for a user."""
        logger.debug("Creating access token in AuthManager", username=user.username, user_id=user.id)
        token = self._tokenizer.create_token(user, expires_delta)
        logger.info("Access token created in AuthManager", username=user.username, user_id=user.id)
        return token

    def validate_token(self, token: str) -> UserAuthData:
        """Validate a token and extract the username."""
        logger.debug("Validating token in AuthManager")
        user_data = self._tokenizer.validate_token(token)
        logger.debug("Token validated in AuthManager")
        return user_data
