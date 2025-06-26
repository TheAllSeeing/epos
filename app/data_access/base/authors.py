


from abc import abstractmethod
from typing import Sequence

from app.data_access.base.base_crud import CrudDataAccess
from app.models.author import AuthorResource


class AuthorsDataAccess(CrudDataAccess[AuthorResource]):
    # noinspection PyMethodOverriding,PySignatureMismatch
    @abstractmethod
    def search(
        self,
        *,
        include_deleted: bool = False,
        name: str | None = None,
    ) -> Sequence[AuthorResource]:
        ...
