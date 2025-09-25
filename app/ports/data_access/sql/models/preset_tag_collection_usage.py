from sqlmodel import Field

from app.ports.data_access.sql.models.base_resource import DBBaseUserResource


class DBPresetTagCollectionUsage(DBBaseUserResource, table=True):
    __tablename__ = 'preset_tag_collection_usages'

    user_id: str = Field(index=True)
    collection_id: str = Field(foreign_key='preset_tag_collections.id')
    color: str | None = None
