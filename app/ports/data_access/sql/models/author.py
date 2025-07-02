from app.ports.data_access.sql.models.base_resource import DBBaseResource


class DBAuthor(DBBaseResource, table=True):
    __tablename__ = 'authors'

    name: str


    def __str__(self):
        return f'<Author {self.name}>'