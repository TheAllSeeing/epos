from sqlmodel import Field

from app.ports.data_access.sql.models.base_resource import DBBaseUserResource


class DBPresetTagUsage(DBBaseUserResource, table=True):
    __tablename__ = 'preset_tag_usages'

    user_id: str = Field(index=True)
    tag_id: str = Field(foreign_key='preset_tags.id')
    collection_id: str = Field(default=None, foreign_key='tag_collections.id')
