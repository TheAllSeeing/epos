


from abc import abstractmethod
from typing import Sequence

from app.data_access.base.base_crud import CrudDataAccess
from app.models.tag_collection import TagCollectionResource


class TagCollectionsDataAccess(CrudDataAccess[TagCollectionResource]):
    @abstractmethod
    def search(
        self,
        user_id: str,
        *,
        include_deleted: bool = False,
        name: str | None = None,
    ) -> Sequence[TagCollectionResource]:
        ...
