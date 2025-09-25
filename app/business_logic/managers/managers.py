from pydantic import BaseModel, ConfigDict

from app.business_logic.managers.author_manager import AuthorManager
from app.business_logic.managers.book_manager import BookManager
from app.business_logic.managers.preset_tag_collections_manager import PresetTagCollectionsManager
from app.business_logic.managers.preset_tags_manager import PresetTagsManager
from app.business_logic.managers.public_book_manager import PublicBookManager
from app.business_logic.managers.tag_collection_manager import TagCollectionManager
from app.business_logic.managers.tag_manager import TagsManager
from app.business_logic.managers.user_manager import UserManager


class Managers(BaseModel):
    authors: AuthorManager
    tags: TagsManager
    tag_collections: TagCollectionManager
    books: BookManager
    users: UserManager
    public_books: PublicBookManager
    preset_tags: PresetTagsManager
    preset_tag_collections: PresetTagCollectionsManager

    model_config = ConfigDict(arbitrary_types_allowed=True)
