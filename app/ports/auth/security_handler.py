from abc import ABC, abstractmethod

from app.models.user import UserResource


class SecurityHandler(ABC):

    @abstractmethod
    def get_current_user(self) -> UserResource:
        pass


class AuthProvider(ABC):
    @abstractmethod
    def get_current_user(self, access_token: str) -> UserResource:
        pass