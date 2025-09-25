from datetime import datetime
from typing import Sequence
from uuid import uuid4

from loguru import logger

from app.business_logic.exceptions import ResourceNotFoundException, ForbiddenActionException
from app.business_logic.user_authorization import UserAuthorization
from app.models.tag import Tag, TagResource
from app.ports.data_access.base.books import BooksDataAccess
from app.ports.data_access.base.preset_tag_usage import PresetTagUsageDataAccess, PresetTagUsageData
from app.ports.data_access.base.preset_tags import PresetTagsDataAccess
from app.ports.data_access.base.tags import TagsDataAccess


class TagsManager:
    def __init__(self,
                 data_access: TagsDataAccess,
                 preset_tags_data_access: PresetTagsDataAccess,
                 preset_tag_usage_data_access: PresetTagUsageDataAccess,
                 books_data_access: BooksDataAccess):
        self._user_tags_data_access = data_access
        self._preset_tags_data_access = preset_tags_data_access
        self._preset_tag_usage_data_access = preset_tag_usage_data_access
        self._books_data_access = books_data_access

    def create(self, user_id: str, tag: Tag, *, user_auth: UserAuthorization) -> TagResource:
        user_auth.validate_allowed_target_user(user_id)
        resource = TagResource(
            **tag.model_dump(),
            id=str(uuid4()),
            created_at=datetime.now(),
            updated_at=datetime.now(),
            is_deleted=False
        )
        return self._user_tags_data_access.create(user_id, resource)

    def update(self, user_id: str, id_: str, tag: Tag, *, user_auth: UserAuthorization) -> TagResource:
        user_auth.validate_allowed_target_user(user_id)
        existing = self._get_by_id(user_id, id_)
        updated_resource = TagResource(
            **tag.model_dump(),
            id=existing.id_,
            created_at=existing.created_at,
            updated_at=datetime.now(),
            is_deleted=existing.is_deleted
        )
        if existing.is_preset:
            if updated_resource.name != existing.name:
                raise ForbiddenActionException('Cannot update preset tag name')
            self._preset_tag_usage_data_access.update(user_id, id_, tag.collection_id)
            return updated_resource

        return self._user_tags_data_access.update(user_id, id_, updated_resource)

    def get(self, user_id: str, id_: str, *, user_auth: UserAuthorization) -> TagResource:
        user_auth.validate_allowed_target_user(user_id)
        return self._get_by_id(user_id, id_)

    def delete(self, user_id: str, id_: str, *, cascade: bool = False, user_auth: UserAuthorization) -> TagResource:
        user_auth.validate_allowed_target_user(user_id)
        existing = self._get_by_id(user_id, id_)
        if existing.is_deleted:
            raise ResourceNotFoundException(f'Resource already deleted', ref=id_)

        linked_books = self._books_data_access.search(user_id, tag=id_)
        if linked_books:
            if not cascade:
                raise ForbiddenActionException('Cannot delete a tag currently in use. Did you mean to cascade?')
            logger.debug('Cascading tag deletion', tag_id=id_, books=linked_books)
            for book in linked_books:
                book.tags = [tag for tag in book.tags if tag != id_]
                self._books_data_access.update(user_id, book.id_, book)
                logger.debug('Removed tag from book during cascade', tag_id=id_, book_id=book.id_)

        if existing.is_preset:
            updated_usage = self._preset_tag_usage_data_access.delete(user_id, id_)
            return self._build_preset_resource(existing, updated_usage)

        return self._user_tags_data_access.delete(user_id, id_)

    def search(
            self, user_id: str, *,
            name: str | None = None,
            collection_id: str | None = None,
            is_preset: bool | None = None,
            include_deleted: bool = False,
            user_auth: UserAuthorization
    ) -> Sequence[TagResource]:
        user_auth.validate_allowed_target_user(user_id)
        results = []

        if not is_preset:
            results.extend(self._user_tags_data_access.search(
                user_id,
                include_deleted=include_deleted,
                name=name,
                collection_id=collection_id
            ))
        if is_preset is None or is_preset:
            preset_usages = self._preset_tag_usage_data_access.search(user_id, collection_id=collection_id,
                                                                      include_deleted=include_deleted)
            results.extend([self._build_preset_resource(self._preset_tags_data_access.get(usage.id_), usage)
                            for usage in preset_usages])
        return results

    def _get_by_id(self, user_id: str, id_: str) -> TagResource:
        try:
            preset_usage_data = self._preset_tag_usage_data_access.get(user_id, id_)
            preset_data = self._preset_tags_data_access.get(id_)
            return self._build_preset_resource(preset_data, preset_usage_data)
        except ResourceNotFoundException:
            return self._user_tags_data_access.get(user_id, id_)

    @staticmethod
    def _build_preset_resource(full_preset: TagResource, usage_data: PresetTagUsageData) -> TagResource:
        return TagResource(
            id=full_preset.id_,
            name=full_preset.name,
            collection_id=usage_data.collection_id,
            created_at=usage_data.created_at,
            updated_at=usage_data.updated_at,
            is_deleted=usage_data.is_deleted,
            is_preset=True
        )
