from sqlmodel import Field
from app.ports.data_access.sql.models.base_resource import DBBaseResource
from app.ports.data_access.sql.models.tag_collection import DBTagCollection


class DBPresetTag(DBBaseResource, table=True):
    __tablename__ = 'preset_tags'

    name: str
    collection_id: str = Field(default=None, foreign_key=f'{DBTagCollection.__tablename__}.id')
