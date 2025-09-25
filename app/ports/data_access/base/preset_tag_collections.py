from abc import abstractmethod
from typing import Sequence

from app.models.tag_collection import TagCollectionResource
from app.ports.data_access.base.global_crud import GlobalCrudDataAccess


class PresetTagCollectionsDataAccess(GlobalCrudDataAccess[TagCollectionResource]):
    @abstractmethod
    def search(self, *, include_deleted: bool = False, name: str | None = None) -> Sequence[TagCollectionResource]:
        """Search preset tag collections by name."""
        ...
