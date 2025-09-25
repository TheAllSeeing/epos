from typing import Sequence

from sqlalchemy.engine import Engine
from sqlmodel import select

from app.ports.data_access.sql.models.author import DBAuthor
from app.ports.data_access.sql.user_core import SqlDataAccessUserCore
from app.ports.data_access.base.authors import AuthorsDataAccess
from app.models.author import AuthorResource


class AuthorsSqlDataAccess(SqlDataAccessUserCore[AuthorResource, DBAuthor], AuthorsDataAccess):
    def __init__(self, engine: Engine):
        super().__init__(DBAuthor, engine)

    def search(
        self,
        user_id: str,
        *,
        include_deleted: bool = False,
        name: str | None = None,
    ) -> Sequence[AuthorResource]:
        with self._session() as session:
            stmt = select(DBAuthor).where(DBAuthor.user_id == user_id)
            if name is not None:
                stmt = stmt.where(DBAuthor.name.ilike(f"%{name}%"))
            if not include_deleted:
                stmt = stmt.where(DBAuthor.is_deleted.is_(False))
            return [self._build_resource_from_db(db_resource)
                    for db_resource in session.exec(stmt).all()]

    def _build_resource_from_db(self, db_instance: DBAuthor) -> AuthorResource:
        return AuthorResource(
            id=db_instance.id,
            name=db_instance.name,
            created_at=db_instance.created_at,
            updated_at=db_instance.updated_at,
            is_deleted=db_instance.is_deleted
        )

    def _build_db_instance_from_resource(self, user_id: str, resource: AuthorResource) -> DBAuthor:
        return DBAuthor(
            id=resource.id_,
            user_id=user_id,
            name=resource.name,
            created_at=resource.created_at,
            updated_at=resource.updated_at,
            is_deleted=resource.is_deleted
        )