from sqlmodel import Field

from app.ports.data_access.sql.models.base_resource import DBBaseUserResource
from app.ports.data_access.sql.models.tag_collection import DBTagCollection


class DBTag(DBBaseUserResource, table=True):
    __tablename__ = 'tags'

    user_id: str
    name: str
    collection_id: str = Field(default=None, foreign_key=f'{DBTagCollection.__tablename__}.id')