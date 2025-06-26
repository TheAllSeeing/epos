from abc import ABC, abstractmethod
from datetime import timedelta
from typing import Optional

from app.models.auth import Token
from app.models.user import UserResource, UserAuthData


class UserTokenizer(ABC):
    """Port for creating and validating user tokens."""

    @abstractmethod
    def create_token(self, user: UserResource, expires_delta: Optional[timedelta] = None) -> Token:
        """
        Create a token for a user.
        
        Args:
            user: The user to create a token for
            expires_delta: Optional expiration time delta
            
        Returns:
            Token: The created token
        """
        ...

    @abstractmethod
    def validate_token(self, token: str) -> UserAuthData:
        """Validate a token and extract the username.
        
        Args:
            token: The token to validate
            
        Returns:
            str: The username extracted from the token
            
        Raises:
            AuthenticationException: If the token is invalid
        """
        ...