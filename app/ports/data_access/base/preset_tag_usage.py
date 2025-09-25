from abc import abstractmethod, ABC
from typing import Sequence

from app.models.base_resource import BaseResource


class PresetTagUsageData(BaseResource):
    collection_id: str


class PresetTagUsageDataAccess(ABC):

    @abstractmethod
    def search(self, user_id: str, *, collection_id: str | None = None, include_deleted: bool = False) -> Sequence[PresetTagUsageData]: ...

    @abstractmethod
    def create(self, user_id: str, tag_id: str, collection_id: str) -> PresetTagUsageData: ...

    @abstractmethod
    def get(self, user_id: str, tag_id: str) -> PresetTagUsageData: ...

    @abstractmethod
    def update(self, user_id: str, tag_id: str, collection_id: str) -> PresetTagUsageData: ...

    @abstractmethod
    def delete(self, user_id: str, tag_id: str) -> PresetTagUsageData: ...
