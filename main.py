from loguru import logger
from sqlmodel import SQLModel, create_engine

import app.entrypoints.fastapi.run
from app import entrypoints
from app.business_logic.managers.preset_tag_collections_manager import PresetTagCollectionsManager
from app.business_logic.managers.preset_tags_manager import PresetTagsManager
from app.config import Config
from app.ports.security_provider.stack_auth_security_provider import StackAuthSecurityProvider
from app.ports.book_providers.google_books.google_api_book_provider import GoogleApiBookProvider
from app.business_logic.managers.author_manager import AuthorManager
from app.business_logic.managers.book_manager import BookManager
from app.business_logic.managers.managers import Managers
from app.business_logic.managers.public_book_manager import PublicBookManager
from app.business_logic.managers.tag_collection_manager import TagCollectionManager
from app.business_logic.managers.tag_manager import TagsManager
from app.business_logic.managers.user_manager import UserManager
from app.ports.data_access.sql import SqlDataAccess
from app.ports.data_access.stack_auth.stackauth_users_data_access import StackAuthUsersDataAccess
from app.logger import setup_logger
from app.utils.stack_auth_client.client import StackAuthClient

SECRET_KEY = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"  # Change this in production!
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


def _create_managers(config: Config) -> Managers:
    engine = create_engine(config.sql.connection_string, echo=False)
    SQLModel.metadata.create_all(engine)

    data_access = SqlDataAccess(engine)
    stack_auth_client = StackAuthClient(config.stack_auth)
    users_data_access = StackAuthUsersDataAccess(stack_auth_client)
    google_book_provider = GoogleApiBookProvider(config.google_books)

    tags_manager = TagsManager(data_access=data_access.tags,
                               preset_tags_data_access=data_access.preset_tags,
                               preset_tag_usage_data_access=data_access.preset_tags_usage,
                               books_data_access=data_access.books)
    return Managers(
        books=BookManager(data_access=data_access.books),
        authors=AuthorManager(data_access=data_access.authors),
        tags=tags_manager,
        tag_collections=TagCollectionManager(user_collections_dal=data_access.tag_collections,
                                             user_tags_manager=tags_manager,
                                             preset_collections_dal=data_access.preset_tag_collections,
                                             preset_collections_usage_dal=data_access.preset_tag_collections_usage,
                                             preset_tags_usage_dal=data_access.preset_tags_usage, ),
        preset_tags=PresetTagsManager(
            preset_collections_data_access=data_access.preset_tag_collections,
            preset_collections_usage_data_access=data_access.preset_tag_collections_usage,
            preset_tags_data_access=data_access.preset_tags,
            preset_tag_usage_data_access=data_access.preset_tags_usage,
        ),
        preset_tag_collections=PresetTagCollectionsManager(
            preset_collections_dal=data_access.preset_tag_collections,
            preset_collections_usage_dal=data_access.preset_tag_collections_usage,
            preset_tags_dal=data_access.preset_tags,
            preset_tags_usage_dal=data_access.preset_tags_usage,
        ),
        users=UserManager(data_access=users_data_access,
                          security_provider=StackAuthSecurityProvider(stack_auth_client)),
        public_books=PublicBookManager(book_provider=google_book_provider),
    )


if __name__ == "__main__":
    setup_logger()
    config = Config()

    logger.debug("Starting Librarian API application")
    entrypoints.fastapi.run.run(
        managers=_create_managers(config),
        server_config=config.server,
        version="0.1.0"
    )
    logger.info("Librarian API application shutdown")
