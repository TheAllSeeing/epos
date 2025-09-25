from datetime import datetime
from typing import Sequence
from uuid import uuid4

from app.business_logic.exceptions import ResourceNotFoundException, BadInputException, ConflictException
from app.business_logic.managers.tag_collection_manager import MISC_COLLECTION
from app.business_logic.user_authorization import UserAuthorization
from app.ports.data_access.base.preset_tag_collection_usage import PresetTagCollectionsUsageDataAccess
from app.ports.data_access.base.preset_tag_collections import PresetTagCollectionsDataAccess
from app.ports.data_access.base.preset_tag_usage import PresetTagUsageDataAccess
from app.ports.data_access.base.preset_tags import PresetTagsDataAccess
from app.models.tag import Tag, TagResource

class BadReferenceException(BadInputException):
    ref: str

class PresetTagsManager:
    def __init__(self,
                 preset_tags_data_access: PresetTagsDataAccess,
                 preset_collections_data_access: PresetTagCollectionsDataAccess,
                 preset_collections_usage_data_access: PresetTagCollectionsUsageDataAccess,
                 preset_tag_usage_data_access: PresetTagUsageDataAccess,):
        self._preset_tags_data_access = preset_tags_data_access
        self._preset_collections_data_access = preset_collections_data_access
        self._preset_collections_usage_data_access = preset_collections_usage_data_access
        self._preset_tag_usage_data_access = preset_tag_usage_data_access

    def create(self, tag: Tag, *, user_auth: UserAuthorization) -> TagResource:
        user_auth.validate_allowed_preset_management()
        try:
            self._preset_collections_data_access.get(tag.collection_id)
        except ResourceNotFoundException as e:
            raise BadReferenceException('Specified tag collection was not found in presets',
                                        ref=tag.collection_id) from e
        resource = TagResource(
            **tag.model_dump(),
            id=str(uuid4()),
            created_at=datetime.now(),
            updated_at=datetime.now(),
            is_deleted=False,
            is_preset=True
        )
        return self._preset_tags_data_access.create(resource)

    def update(self, id_: str, tag: Tag, *, user_auth: UserAuthorization) -> TagResource:
        user_auth.validate_allowed_preset_management()
        existing = self._preset_tags_data_access.get(id_)
        resource = TagResource(
            **tag.model_dump(),
            id=existing.id_,
            created_at=existing.created_at,
            updated_at=datetime.now(),
            is_deleted=existing.is_deleted,
            is_preset=True
        )
        return self._preset_tags_data_access.update(id_, resource)

    def get(self, id_: str) -> TagResource:
        return self._preset_tags_data_access.get(id_)

    def delete(self, id_: str, *, user_auth: UserAuthorization) -> TagResource:
        user_auth.validate_allowed_preset_management()
        return self._preset_tags_data_access.delete(id_)

    def search(self, *, name: str | None = None, collection_id: str | None = None, include_deleted: bool = False) -> \
    Sequence[TagResource]:
        return self._preset_tags_data_access.search(
            include_deleted=include_deleted,
            name=name,
            collection_id=collection_id
        )

    def add_to_user(self, tag_id: str, user_id: str, collection_id: str | None = None, *,
                    user_auth: UserAuthorization) -> None:
        user_auth.validate_allowed_target_user(user_id)

        try:
            self._preset_tag_usage_data_access.get(user_id, tag_id)
            raise ConflictException('Preset tag was already added', conflict_field='tag_id', conflict_value=tag_id)
        except ResourceNotFoundException:
            pass

        preset_tag = self._preset_tags_data_access.get(tag_id)
        user_collections = self._preset_collections_usage_data_access.search(user_id)
        if not collection_id:
            if any(user_collection.id_ == preset_tag.collection_id for user_collection  in user_collections):
                collection_id = preset_tag.collection_id
            else:
                collection_id = MISC_COLLECTION.id_
        self._preset_tag_usage_data_access.create(user_id, tag_id, collection_id)
