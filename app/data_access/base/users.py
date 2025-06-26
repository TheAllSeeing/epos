from abc import ABC, abstractmethod
from typing import Sequence, Optional

from app.models.user import UserResource


class UsersDataAccess(ABC):
    """User-specific CRUD+search contract."""

    @abstractmethod
    def create(self, instance: UserResource, hashed_password: str = "") -> UserResource:
        """Create a new user."""
        ...

    @abstractmethod
    def update(self, id_: str, updated_instance: UserResource, hashed_password: str = None) -> UserResource:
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
    def search(self, *, include_deleted: bool = False) -> Sequence[UserResource]:
        """Search for users."""
        ...
