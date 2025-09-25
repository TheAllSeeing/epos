from abc import abstractmethod
from typing import Sequence
from app.ports.data_access.base.global_crud import GlobalCrudDataAccess
from app.models.tag import TagResource


class PresetTagsDataAccess(GlobalCrudDataAccess[TagResource]):
    @abstractmethod
    def search(self, *, include_deleted: bool = False, name: str | None = None, collection_id: str | None = None) -> \
    Sequence[TagResource]:
        """Search preset tags by name or collection."""
        ...
