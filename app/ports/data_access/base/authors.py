


from abc import abstractmethod
from typing import Sequence

from app.ports.data_access.base.base_crud import UserCrudDataAccess
from app.models.author import AuthorResource


class AuthorsDataAccess(UserCrudDataAccess[AuthorResource]):
    # noinspection PyMethodOverriding,PySignatureMismatch
    @abstractmethod
    def search(
        self,
        user_id: str,
        *,
        include_deleted: bool = False,
        name: str | None = None,
    ) -> Sequence[AuthorResource]:
        ...
