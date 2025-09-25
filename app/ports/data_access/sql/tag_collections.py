from typing import Sequence

from sqlalchemy.engine import Engine
from sqlmodel import select

from app.ports.data_access.sql.models.tag_collection import DBTagCollection
from app.ports.data_access.sql.user_core import SqlDataAccessUserCore
from app.ports.data_access.base.tag_collections import TagCollectionsDataAccess
from app.models.tag_collection import TagCollectionResource


class TagCollectionsSqlDataAccess(SqlDataAccessUserCore[TagCollectionResource, DBTagCollection], TagCollectionsDataAccess):
    def __init__(self, engine: Engine):
        super().__init__(DBTagCollection, engine)

    def search(
        self,
        user_id: str,
        *,
        include_deleted: bool = False,
        name: str | None = None,
    ) -> Sequence[TagCollectionResource]:
        with self._session() as session:
            stmt = select(DBTagCollection).where(DBTagCollection.user_id == user_id)
            if user_id is not None:
                stmt = stmt.where(DBTagCollection.user_id == user_id)
            if name is not None:
                stmt = stmt.where(DBTagCollection.name.ilike(f"%{name}%"))
            if not include_deleted:
                stmt = stmt.where(DBTagCollection.is_deleted.is_(False))
            return [self._build_resource_from_db(db_resource)
                    for db_resource in session.exec(stmt).all()]


    def _build_resource_from_db(self, db_instance: DBTagCollection) -> TagCollectionResource:
        return TagCollectionResource(
            id=db_instance.id,
            name=db_instance.name,
            color=db_instance.color,
            created_at=db_instance.created_at,
            updated_at=db_instance.updated_at,
            is_deleted=db_instance.is_deleted
        )

    def _build_db_instance_from_resource(self, user_id: str, resource: TagCollectionResource) -> DBTagCollection:
        return DBTagCollection(
            id=resource.id_,
            user_id=user_id,
            name=resource.name,
            color=str(resource.color),
            created_at=resource.created_at,
            updated_at=resource.updated_at,
            is_deleted=resource.is_deleted
        )

