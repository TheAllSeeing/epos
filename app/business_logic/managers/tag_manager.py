from datetime import datetime
from typing import Sequence
from uuid import uuid4

from app.data_access.base.tags import TagsDataAccess
from app.models.tag import Tag, TagResource


class TagManager:
    def __init__(self, data_access: TagsDataAccess):
        self._data_access = data_access

    def create(self, user_id: str, tag: Tag) -> TagResource:
        resource = TagResource(
            **tag.model_dump(),
            id=str(uuid4()),
            created_at=datetime.now(),
            updated_at=datetime.now(),
            is_deleted=False
        )
        return self._data_access.create(user_id, resource)

    def update(self, user_id: str, id_: str, tag: Tag) -> TagResource:
        existing = self._data_access.get(user_id, id_)
        resource = TagResource(
            **tag.model_dump(),
            id=existing.id_,
            created_at=existing.created_at,
            updated_at=datetime.now(),
            is_deleted=existing.is_deleted
        )
        return self._data_access.update(user_id, id_, resource)

    def get(self, user_id: str, id_: str) -> TagResource:
        return self._data_access.get(user_id, id_)

    def delete(self, user_id: str, id_: str) -> TagResource:
        return self._data_access.delete(user_id, id_)

    def search(
        self, *, name: str | None = None, collection_id: int | None = None, include_deleted: bool = False
    ) -> Sequence[TagResource]:
        return self._data_access.search(
            include_deleted=include_deleted, 
            name=name, 
            collection_id=collection_id
        )
