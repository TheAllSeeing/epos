from app.ports.data_access.sql.models.base_resource import DBBaseUserResource


class DBAuthor(DBBaseUserResource, table=True):
    __tablename__ = 'authors'

    name: str


    def __str__(self):
        return f'<Author {self.name}>'