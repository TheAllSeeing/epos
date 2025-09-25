from app.ports.data_access.sql.models.base_resource import DBBaseUserResource


class DBTagCollection(DBBaseUserResource, table=True):
    __tablename__ = 'tag_collections'

    user_id: str
    name: str
    color: str | None = None