from abc import ABC, abstractmethod
from typing import Sequence
from app.models.base_resource import BaseResource

class GlobalCrudDataAccess[TResource: BaseResource](ABC):
    """Global CRUD+search contract for preset resources (no user_id required)."""

    @abstractmethod
    def create(self, instance: TResource) -> TResource:
        ...

    @abstractmethod
    def update(self, id_: str, updated_instance: TResource) -> TResource:
        ...

    @abstractmethod
    def get(self, id_: str) -> TResource:
        ...

    @abstractmethod
    def delete(self, id_: str) -> TResource:
        ...

    @abstractmethod
    def search(self, *, include_deleted: bool = False) -> Sequence[TResource]:
        ...
