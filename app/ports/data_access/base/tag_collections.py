


from abc import abstractmethod
from typing import Sequence

from app.ports.data_access.base.base_crud import UserCrudDataAccess
from app.models.tag_collection import TagCollectionResource


class TagCollectionsDataAccess(UserCrudDataAccess[TagCollectionResource]):
    @abstractmethod
    def search(
        self,
        user_id: str,
        *,
        include_deleted: bool = False,
        name: str | None = None,
    ) -> Sequence[TagCollectionResource]:
        ...
