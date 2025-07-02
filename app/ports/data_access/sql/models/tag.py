from sqlmodel import Field

from app.ports.data_access.sql.models.base_resource import DBBaseResource
from app.ports.data_access.sql.models.tag_collection import DBTagCollection


class DBTag(DBBaseResource, table=True):
    __tablename__ = 'tags'

    user_id: str
    name: str
    collection_id: int | None = Field(default=None, foreign_key=f'{DBTagCollection.__tablename__}.id')