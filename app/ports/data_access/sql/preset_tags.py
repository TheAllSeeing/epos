from typing import Sequence

from sqlalchemy.engine import Engine
from sqlmodel import select, Session

from app.models.tag import TagResource
from app.ports.data_access.base.preset_tags import PresetTagsDataAccess
from app.ports.data_access.sql.global_core import SqlDataAccessGlobalCore
from app.ports.data_access.sql.models.preset_tag import DBPresetTag


class PresetTagsSqlDataAccess(SqlDataAccessGlobalCore[TagResource, DBPresetTag], PresetTagsDataAccess):
    def __init__(self, engine: Engine):
        super().__init__(DBPresetTag, engine)

    def search(self, *, include_deleted: bool = False, name: str | None = None, collection_id: str | None = None) -> \
    Sequence[TagResource]:
        with self._session() as session:
            stmt = select(DBPresetTag)
            if name is not None:
                stmt = stmt.where(DBPresetTag.name.ilike(f"%{name}%"))
            if collection_id is not None:
                stmt = stmt.where(DBPresetTag.collection_id == collection_id)
            if not include_deleted:
                stmt = stmt.where(DBPresetTag.is_deleted.is_(False))
            return [self._build_resource_from_db(db_resource)
                    for db_resource in session.exec(stmt).all()]

    def _session(self):
        return Session(self._engine)

    def _build_resource_from_db(self, db_instance: DBPresetTag) -> TagResource:
        return TagResource(
            id=db_instance.id,
            name=db_instance.name,
            collection_id=db_instance.collection_id,
            created_at=db_instance.created_at,
            updated_at=db_instance.updated_at,
            is_deleted=getattr(db_instance, 'is_deleted', False),
            is_preset=True
        )

    def _build_db_instance_from_resource(self, resource: TagResource) -> DBPresetTag:
        return DBPresetTag(
            id=resource.id_,
            name=resource.name,
            collection_id=resource.collection_id,
            created_at=resource.created_at,
            updated_at=resource.updated_at,
            is_deleted=resource.is_deleted,
        )
