from app.ports.data_access.sql.models.base_resource import DBBaseResource


class DBPresetTagCollection(DBBaseResource, table=True):
    __tablename__ = 'preset_tag_collections'

    name: str
    color: str | None = None
