from abc import ABC, abstractmethod
from typing import Sequence, Optional

from app.models.user import UserResource, UserCreationRequest, UserUpdateRequest


class UsersDataAccess(ABC):
    """User-specific CRUD+search contract."""

    @abstractmethod
    def create(self, creation_request: UserCreationRequest) -> UserResource:
        """Create a new user."""
        ...

    @abstractmethod
    def update(self, id_: str, update_request: UserUpdateRequest) -> UserResource:
        """Update an existing user."""
        ...

    @abstractmethod
    def get(self, id_: str) -> UserResource:
        """Get a user by ID."""
        ...

    @abstractmethod
    def delete(self, id_: str):
        """Delete a user."""
        ...

    @abstractmethod
    def search(self, *, display_name: str = None, email: str = None) -> Sequence[UserResource]:
        """Search for users."""
        ...
