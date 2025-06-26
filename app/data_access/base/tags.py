


from abc import abstractmethod
from typing import Sequence

from app.data_access.base.base_crud import CrudDataAccess
from app.models.tag import TagResource


class TagsDataAccess(CrudDataAccess[TagResource]):
    @abstractmethod
    def search(
        self,
        *,
        include_deleted: bool = False,
        user_id: str | None = None,
        name: str | None = None,
        collection_id: int | None = None,
    ) -> Sequence[TagResource]:
        ...
