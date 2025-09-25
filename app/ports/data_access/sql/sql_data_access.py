from passlib.context import CryptContext
from sqlalchemy.engine import Engine

from app.ports.data_access.sql.authors import AuthorsSqlDataAccess
from app.ports.data_access.sql.books import BooksSqlDataAccess
from app.ports.data_access.sql.tag_collections import TagCollectionsSqlDataAccess
from app.ports.data_access.sql.tags import TagsSqlDataAccess


class SqlDataAccess:
    """Concrete aggregator exposing Sql implementations."""

    def __init__(self, engine: Engine, password_crypt_context: CryptContext):
        self.books = BooksSqlDataAccess(engine)
        self.authors = AuthorsSqlDataAccess(engine)
        self.tag_collections = TagCollectionsSqlDataAccess(engine)
        self.tags = TagsSqlDataAccess(engine)
        # self.users = UsersSqlDataAccess(engine, password_crypt_context)