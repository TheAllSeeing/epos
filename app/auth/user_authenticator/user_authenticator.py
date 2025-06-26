from abc import ABC, abstractmethod
from typing import Optional

from app.models.user import UserResource


class UserAuthenticator(ABC):
    """Port for authenticating users."""

    @abstractmethod
    def authenticate(self, username: str, password: str) -> UserResource:
        """Authenticate a user with username and password.
        
        Args:
            username: The username to authenticate
            password: The plain text password to verify
            
        Returns:
            UserResource: The authenticated user
            
        Raises:
            AuthenticationException: If authentication fails
        """
        ...