from datetime import datetime
from typing import Sequence
from uuid import uuid4

from app.business_logic.exceptions import BadInputException, ForbiddenActionException, ConflictException, \
    ResourceNotFoundException
from app.business_logic.user_authorization import UserAuthorization
from app.models.tag_collection import TagCollection, TagCollectionResource
from app.ports.data_access.base.preset_tag_collection_usage import PresetTagCollectionsUsageDataAccess
from app.ports.data_access.base.preset_tag_collections import PresetTagCollectionsDataAccess
from app.ports.data_access.base.preset_tag_usage import PresetTagUsageDataAccess
from app.ports.data_access.base.preset_tags import PresetTagsDataAccess


class BadReferenceException(BadInputException):
    bad_refs: list[str]


class PresetTagCollectionsManager:
    def __init__(self,
                 preset_collections_dal: PresetTagCollectionsDataAccess,
                 preset_collections_usage_dal: PresetTagCollectionsUsageDataAccess,
                 preset_tags_dal: PresetTagsDataAccess,
                 preset_tags_usage_dal: PresetTagUsageDataAccess):
        self._preset_collections_data_access = preset_collections_dal
        self._collections_usage_dal = preset_collections_usage_dal
        self._preset_tags_dal = preset_tags_dal
        self._preset_tags_usage_dal = preset_tags_usage_dal

    def create(self, collection: TagCollection, *, user_auth: UserAuthorization) -> TagCollectionResource:
        user_auth.validate_allowed_preset_management()
        resource = TagCollectionResource(
            **collection.model_dump(),
            id=str(uuid4()),
            created_at=datetime.now(),
            updated_at=datetime.now(),
            is_deleted=False,
            is_preset=True
        )
        return self._preset_collections_data_access.create(resource)

    def update(self, id_: str, collection: TagCollection, *, user_auth: UserAuthorization) -> TagCollectionResource:
        user_auth.validate_allowed_preset_management()
        existing = self._preset_collections_data_access.get(id_)
        resource = TagCollectionResource(
            **collection.model_dump(),
            id=existing.id_,
            created_at=existing.created_at,
            updated_at=datetime.now(),
            is_deleted=existing.is_deleted,
            is_preset=True
        )
        return self._preset_collections_data_access.update(id_, resource)

    def get(self, id_: str) -> TagCollectionResource:
        return self._preset_collections_data_access.get(id_)

    def delete(self, id_: str, *, user_auth: UserAuthorization) -> TagCollectionResource:
        user_auth.validate_allowed_preset_management()
        return self._preset_collections_data_access.delete(id_)

    def search(self, *, name: str | None = None, include_deleted: bool = False) -> Sequence[TagCollectionResource]:
        return self._preset_collections_data_access.search(
            include_deleted=include_deleted,
            name=name
        )

    def add_to_user(self, collection_id: str, user_id: str, color: str | None = None, tags: list[str] | None = None, *,
                    user_auth: UserAuthorization) -> None:
        user_auth.validate_allowed_target_user(user_id)
        preset_tag_collection = self._preset_collections_data_access.get(collection_id)
        all_collection_preset_tags = self._preset_tags_dal.search(collection_id=collection_id)
        try:
            used_collection = self._collections_usage_dal.get(user_id, collection_id)
            raise ConflictException('Cannot add an already added collection',
                                    conflict_field='collection_ids', conflict_value=collection_id)
        except ResourceNotFoundException:
            pass

        bad_tags = set(tags) - set(tag.id_ for tag in all_collection_preset_tags)
        if bad_tags:
            raise BadReferenceException('Some of the specified tag to add are not part of this preset collection',
                                        bad_refs=list(bad_tags))

        all_used_tags = {tag.id_ for tag in self._preset_tags_usage_dal.search(user_id)}
        used_sent_tags = set(tags) & all_used_tags
        if used_sent_tags:
            raise ConflictException('Cannot add an already added tag',
                                    conflict_field='tag_ids',
                                    conflict_value=list(used_sent_tags))


        color = color or preset_tag_collection.color
        self._collections_usage_dal.create(user_id, collection_id, color)
        for tag_id in tags:
            self._preset_tags_usage_dal.create(user_id, tag_id, collection_id)
