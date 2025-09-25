
from sqlalchemy.engine import Engine

from .authors import AuthorsSqlDataAccess
from .books import BooksSqlDataAccess
from .preset_tag_collection_usage import PresetTagCollectionsUsageSqlDataAccess
from .preset_tag_usage import PresetTagsUsageSqlDataAccess
from .tag_collections import TagCollectionsSqlDataAccess
from .tags import TagsSqlDataAccess
from .users import UsersSqlDataAccess
from .preset_tags import PresetTagsSqlDataAccess
from .preset_tag_collections import PresetTagCollectionsSqlDataAccess


class SqlDataAccess:
    """Concrete aggregator exposing Sql implementations."""

    def __init__(self, engine: Engine):
        self.books = BooksSqlDataAccess(engine)
        self.authors = AuthorsSqlDataAccess(engine)
        self.tag_collections = TagCollectionsSqlDataAccess(engine)
        self.tags = TagsSqlDataAccess(engine)
        self.preset_tags = PresetTagsSqlDataAccess(engine)
        self.preset_tag_collections = PresetTagCollectionsSqlDataAccess(engine)
        self.preset_tags_usage = PresetTagsUsageSqlDataAccess(engine)
        self.preset_tag_collections_usage = PresetTagCollectionsUsageSqlDataAccess(engine)
