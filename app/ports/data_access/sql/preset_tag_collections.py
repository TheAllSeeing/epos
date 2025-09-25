from typing import Sequence

from sqlalchemy.engine import Engine
from sqlmodel import select

from app.models.tag_collection import TagCollectionResource
from app.ports.data_access.base.preset_tag_collections import PresetTagCollectionsDataAccess
from app.ports.data_access.sql.global_core import SqlDataAccessGlobalCore
from app.ports.data_access.sql.models.preset_tag_collection import DBPresetTagCollection


class PresetTagCollectionsSqlDataAccess(SqlDataAccessGlobalCore[TagCollectionResource, DBPresetTagCollection],
                                        PresetTagCollectionsDataAccess):
    def __init__(self, engine: Engine):
        super().__init__(DBPresetTagCollection, engine)

    def search(self, *, include_deleted: bool = False, name: str | None = None) -> Sequence[TagCollectionResource]:
        with self._session() as session:
            stmt = select(DBPresetTagCollection)
            if name is not None:
                stmt = stmt.where(DBPresetTagCollection.name.ilike(f"%{name}%"))
            if not include_deleted:
                stmt = stmt.where(DBPresetTagCollection.is_deleted.is_(False))
            return [self._build_resource_from_db(db_resource)
                    for db_resource in session.exec(stmt).all()]

    def _build_resource_from_db(self, db_instance: DBPresetTagCollection) -> TagCollectionResource:
        return TagCollectionResource(
            id=db_instance.id,
            name=db_instance.name,
            color=db_instance.color,
            created_at=db_instance.created_at,
            updated_at=db_instance.updated_at,
            is_deleted=db_instance.is_deleted,
            is_preset=True
        )

    def _build_db_instance_from_resource(self, resource: TagCollectionResource) -> DBPresetTagCollection:
        return DBPresetTagCollection(
            id=resource.id_,
            name=resource.name,
            color=str(resource.color),
            created_at=resource.created_at,
            updated_at=resource.updated_at,
            is_deleted=resource.is_deleted,
        )
