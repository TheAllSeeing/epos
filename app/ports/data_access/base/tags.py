


from abc import abstractmethod
from typing import Sequence

from app.ports.data_access.base.base_crud import CrudDataAccess
from app.models.tag import TagResource


class TagsDataAccess(CrudDataAccess[TagResource]):
    @abstractmethod
    def search(
        self,
        user_id: str,
        *,
        include_deleted: bool = False,
        name: str | None = None,
        collection_id: int | None = None,
    ) -> Sequence[TagResource]:
        ...
