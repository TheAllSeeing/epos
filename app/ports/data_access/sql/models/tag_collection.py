from sqlmodel import Field

from app.data_access.sql.models.base_resource import DBBaseResource


class DBTagCollection(DBBaseResource, table=True):
    __tablename__ = 'tag_collections'

    user_id: str
    name: str
    color: str | None = None