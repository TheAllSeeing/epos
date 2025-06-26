from app.data_access.sql.models.base_resource import DBBaseResource


class DBAuthor(DBBaseResource, table=True):
    __tablename__ = 'authors'

    name: str