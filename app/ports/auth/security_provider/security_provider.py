from abc import ABC, abstractmethod

from app.models.user import UserResource


class SecurityProvider(ABC):

    @abstractmethod
    def validate_auth(self, access_token: str) -> UserResource:
        pass



