from typing import Sequence

from sqlalchemy.engine import Engine
from sqlmodel import select

from app.ports.data_access.base.tags import TagsDataAccess
from app.ports.data_access.sql.user_core import SqlDataAccessUserCore
from app.ports.data_access.sql.models.tag import DBTag
from app.models.tag import TagResource


class TagsSqlDataAccess(SqlDataAccessUserCore[TagResource, DBTag], TagsDataAccess):
    def __init__(self, engine: Engine):
        SqlDataAccessUserCore.__init__(self, DBTag, engine)

    def search(
        self,
        user_id: str,
        *,
        include_deleted: bool = False,
        name: str | None = None,
        collection_id: str | None = None,
    ) -> Sequence[TagResource]:
        with self._session() as session:
            stmt = select(DBTag)
            if user_id is not None:
                stmt = stmt.where(DBTag.user_id == user_id)
            if name is not None:
                stmt = stmt.where(DBTag.name.ilike(f"%{name}%"))
            if collection_id is not None:
                stmt = stmt.where(DBTag.collection_id == collection_id)
            if not include_deleted:
                stmt = stmt.where(DBTag.is_deleted.is_(False))
            return [self._build_resource_from_db(db_resource)
                    for db_resource in session.exec(stmt).all()]

    def _build_resource_from_db(self, db_instance: DBTag) -> TagResource:
        return TagResource(
            id=db_instance.id,
            name=db_instance.name,
            collection_id=db_instance.collection_id,
            created_at=db_instance.created_at,
            updated_at=db_instance.updated_at,
            is_deleted=db_instance.is_deleted
        )

    def _build_db_instance_from_resource(self, user_id: str, resource: TagResource) -> DBTag:
        return DBTag(
            id=resource.id_,
            user_id=user_id,
            name=resource.name,
            collection_id=resource.collection_id,
            created_at=resource.created_at,
            updated_at=resource.updated_at,
            is_deleted=resource.is_deleted
        )