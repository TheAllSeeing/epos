from abc import abstractmethod, ABC
from typing import Sequence

from pydantic_extra_types.color import Color

from app.models.base_resource import BaseResource


class PresetTagCollectionUsageData(BaseResource):
    color: Color


class PresetTagCollectionsUsageDataAccess(ABC):
    @abstractmethod
    def search(self, user_id: str, *, include_deleted: bool = False) -> Sequence[PresetTagCollectionUsageData]: ...

    @abstractmethod
    def create(self, user_id: str, collection_id: str, color: str) -> PresetTagCollectionUsageData: ...

    @abstractmethod
    def get(self, user_id: str, collection_id: str) -> PresetTagCollectionUsageData: ...

    @abstractmethod
    def update(self, user_id: str, collection_id: str, color: str) -> PresetTagCollectionUsageData: ...

    @abstractmethod
    def delete(self, user_id: str, collection_id: str) -> PresetTagCollectionUsageData: ...
