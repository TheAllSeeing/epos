
from sqlalchemy.engine import Engine

from .authors import AuthorsSQLDataAccess
from .books import BooksSQLDataAccess
from .tag_collections import TagCollectionsSQLDataAccess
from .tags import TagsSQLDataAccess
from .users import UsersSQLDataAccess


class SqlDataAccess:
    """Concrete aggregator exposing SQL implementations."""

    def __init__(self, engine: Engine):
        self.books = BooksSQLDataAccess(engine)
        self.authors = AuthorsSQLDataAccess(engine)
        self.tag_collections = TagCollectionsSQLDataAccess(engine)
        self.tags = TagsSQLDataAccess(engine)
        self.users = UsersSQLDataAccess(engine)
