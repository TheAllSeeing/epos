from passlib.context import CryptContext
from sqlalchemy.engine import Engine

from app.data_access.sql.authors import AuthorsSQLDataAccess
from app.data_access.sql.books import BooksSQLDataAccess
from app.data_access.sql.tag_collections import TagCollectionsSQLDataAccess
from app.data_access.sql.tags import TagsSQLDataAccess
from app.data_access.sql.users import UsersSQLDataAccess


class SqlDataAccess:
    """Concrete aggregator exposing SQL implementations."""

    def __init__(self, engine: Engine, password_crypt_context: CryptContext):
        self.books = BooksSQLDataAccess(engine)
        self.authors = AuthorsSQLDataAccess(engine)
        self.tag_collections = TagCollectionsSQLDataAccess(engine)
        self.tags = TagsSQLDataAccess(engine)
        self.users = UsersSQLDataAccess(engine, password_crypt_context)