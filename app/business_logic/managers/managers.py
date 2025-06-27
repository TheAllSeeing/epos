from pydantic import BaseModel, ConfigDict

from app.business_logic.managers.auth_manager import AuthManager
from app.business_logic.managers.author_manager import AuthorManager
from app.business_logic.managers.book_manager import BookManager
from app.business_logic.managers.public_book_manager import PublicBookManager
from app.business_logic.managers.tag_collection_manager import TagCollectionManager
from app.business_logic.managers.tag_manager import TagManager
from app.business_logic.managers.user_manager import UserManager


class Managers(BaseModel):
    authors: AuthorManager
    tags: TagManager
    tag_collections: TagCollectionManager
    books: BookManager
    users: UserManager
    auth: AuthManager
    public_books: PublicBookManager

    model_config = ConfigDict(arbitrary_types_allowed=True)
