from datetime import datetime
from typing import Sequence
from uuid import uuid4

from app.business_logic.exceptions import ForbiddenActionException, ResourceNotFoundException
from app.business_logic.managers.tag_manager import TagsManager
from app.business_logic.user_authorization import UserAuthorization
from app.ports.data_access.base.preset_tag_collection_usage import PresetTagCollectionsUsageDataAccess, \
    PresetTagCollectionUsageData
from app.ports.data_access.base.preset_tag_usage import PresetTagUsageDataAccess
from app.ports.data_access.base.preset_tags import PresetTagsDataAccess
from app.ports.data_access.base.tag_collections import TagCollectionsDataAccess
from app.ports.data_access.base.preset_tag_collections import PresetTagCollectionsDataAccess
from app.models.tag_collection import TagCollection, TagCollectionResource
from app.ports.data_access.base.tags import TagsDataAccess

MISC_COLLECTION = TagCollectionResource(
    id='misc', # 'c4bc830f-f1de-4f34-ad9d-7cff38e74df2'
    name='Miscellaneous',
    color='#a88d42',
    is_preset=True,
    created_at=datetime(2025, 7, 11),
    updated_at=datetime(2025, 7, 11),
    is_deleted=False,
)


class TagCollectionManager:
    def __init__(self,
                 user_collections_dal: TagCollectionsDataAccess,
                 user_tags_manager: TagsManager,
                 preset_collections_dal: PresetTagCollectionsDataAccess,
                 preset_collections_usage_dal: PresetTagCollectionsUsageDataAccess,
                 preset_tags_usage_dal: PresetTagUsageDataAccess):
        self._user_collections_data_access = user_collections_dal
        self._user_tags_manager = user_tags_manager
        self._preset_collections_data_access = preset_collections_dal
        self._preset_collections_usage_dal = preset_collections_usage_dal
        self._tags_usage_dal = preset_tags_usage_dal
        self._hardcoded_collections = {MISC_COLLECTION.id_: MISC_COLLECTION}

    def create(self, user_id: str, collection: TagCollection, *, user_auth: UserAuthorization) -> TagCollectionResource:
        user_auth.validate_allowed_target_user(user_id)
        resource = TagCollectionResource(
            **collection.model_dump(),
            id=str(uuid4()),
            created_at=datetime.now(),
            updated_at=datetime.now(),
            is_deleted=False
        )
        return self._user_collections_data_access.create(user_id, resource)

    def get(self, user_id: str, id_: str, *, user_auth: UserAuthorization) -> TagCollectionResource:
        user_auth.validate_allowed_target_user(user_id)
        return self._get_by_id(user_id, id_)

    def update(self, user_id: str, id_: str, collection: TagCollection, *,
               user_auth: UserAuthorization) -> TagCollectionResource:
        user_auth.validate_allowed_target_user(user_id)

        if id_ in self._hardcoded_collections:
            raise ForbiddenActionException(
                f'Cannot update the hardcoded collection {self._hardcoded_collections[id_].name}')
        existing = self._get_by_id(user_id, id_)
        resource = TagCollectionResource(
            **collection.model_dump(),
            id=existing.id_,
            created_at=existing.created_at,
            updated_at=datetime.now(),
            is_deleted=existing.is_deleted
        )

        if existing.is_preset:
            if existing.name != collection.name:
                raise ForbiddenActionException('Cannot update preset collection name.')
            updated_usage = self._preset_collections_usage_dal.update(user_id, id_, str(collection.color))
            return self._build_preset_resource(existing, updated_usage)
        return self._user_collections_data_access.update(user_id, id_, resource)

    def delete(self, user_id: str, id_: str, *, user_auth: UserAuthorization) -> TagCollectionResource:
        user_auth.validate_allowed_target_user(user_id)
        if id_ in self._hardcoded_collections:
            raise ForbiddenActionException(
                f'Cannot delete the hardcoded collection {self._hardcoded_collections[id_].name}'
            )
        collection = self._get_by_id(user_id, id_)
        if collection.is_deleted:
            raise ResourceNotFoundException(f'Resource already deleted', ref=id_)

        linked_tags = self._user_tags_manager.search(user_id, collection_id=id_, user_auth=user_auth)
        if linked_tags:
            raise ForbiddenActionException('Cannot delete a tag collection that contains tags. Did you mean to cascade?')

        if collection.is_preset:
            updated_usage = self._preset_collections_usage_dal.delete(user_id, id_)
            return self._build_preset_resource(collection, updated_usage)
        return self._user_collections_data_access.delete(user_id, id_)

    def search(self, user_id: str, *,
               name: str | None = None,
               is_preset: bool | None = None,
               include_deleted: bool = False,
               user_auth: UserAuthorization) -> Sequence[TagCollectionResource]:
        user_auth.validate_allowed_target_user(user_id)
        results = []
        if not is_preset:
            results.extend(
                self._user_collections_data_access.search(user_id, include_deleted=include_deleted, name=name))
        if is_preset is None or is_preset:
            preset_usages = self._preset_collections_usage_dal.search(user_id, include_deleted=include_deleted)
            results.extend([
                self._build_preset_resource(self._preset_collections_data_access.get(usage.id_), usage)
                for usage in preset_usages
            ])

        results.extend([
            collection for collection in self._hardcoded_collections.values()
            if (all((not name or name in collection.name.lower(),
                     not collection.is_deleted or include_deleted,
                     is_preset is None or is_preset and collection.is_preset or not is_preset and not collection.is_preset)))
        ])

        return results

    def _get_by_id(self, user_id: str, id_: str) -> TagCollectionResource:
        try:
            return self._hardcoded_collections[id_]
        except KeyError:
            try:
                preset_usage_data = self._preset_collections_usage_dal.get(user_id, id_)
                preset_data = self._preset_collections_data_access.get(id_)
                return self._build_preset_resource(preset_data, preset_usage_data)
            except ResourceNotFoundException:
                return self._user_collections_data_access.get(user_id, id_)

    @staticmethod
    def _build_preset_resource(full_preset: TagCollectionResource,
                               usage_data: PresetTagCollectionUsageData) -> TagCollectionResource:
        return TagCollectionResource(
            id=full_preset.id_,
            name=full_preset.name,
            color=usage_data.color,
            created_at=usage_data.created_at,
            updated_at=usage_data.updated_at,
            is_deleted=usage_data.is_deleted,
            is_preset=True
        )
