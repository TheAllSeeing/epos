from abc import ABC, abstractmethod
from typing import Sequence, Optional

from app.models.user import UserResource, UserCreationRequest, UserUpdateRequest


class UsersDataAccess(ABC):
    """User-specific CRUD+search contract."""

    @abstractmethod
    def create(self, user_creation_request: UserCreationRequest) -> UserResource:
        """Create a new user."""
        ...

    @abstractmethod
    def update(self, id_: str, user_update_request: UserUpdateRequest) -> UserResource:
        """Update an existing user."""
        ...

    @abstractmethod
    def get(self, id_: str) -> UserResource:
        """Get a user by ID."""
        ...

    @abstractmethod
    def get_by_username(self, username: str) -> Optional[UserResource]:
        """Get a user by username."""
        ...

    @abstractmethod
    def get_by_email(self, email: str) -> Optional[UserResource]:
        """Get a user by email."""
        ...

    @abstractmethod
    def delete(self, id_: str) -> UserResource:
        """Delete a user."""
        ...

    @abstractmethod
    def search(self, *, username: str = None, email: str = None, include_deleted: bool = False) -> Sequence[UserResource]:
        """Search for users."""
        ...
