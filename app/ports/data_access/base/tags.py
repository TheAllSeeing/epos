


from abc import abstractmethod
from typing import Sequence

from app.ports.data_access.base.base_crud import UserCrudDataAccess
from app.models.tag import TagResource


class TagsDataAccess(UserCrudDataAccess[TagResource]):
    @abstractmethod
    def search(
        self,
        user_id: str,
        *,
        include_deleted: bool = False,
        name: str | None = None,
        collection_id: str | None = None,
    ) -> Sequence[TagResource]:
        ...
