


from abc import ABC, abstractmethod
from typing import Sequence

from app.models.base_resource import BaseResource


class UserCrudDataAccess[TResource: BaseResource](ABC):
    """Resource‑agnostic CRUD+search contract."""

    @abstractmethod
    def create(self, user_id: str, instance: TResource) -> TResource: ...

    @abstractmethod
    def update(self, user_id: str, id_: str, updated_instance: TResource) -> TResource: ...

    @abstractmethod
    def get(self, user_id: str, id_: str) -> TResource: ...

    @abstractmethod
    def delete(self, user_id: str, id_: str) -> TResource: ...

    @abstractmethod
    def search(self, user_id: str, *, include_deleted: bool = False) -> Sequence[TResource]: ...
