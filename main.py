

from loguru import logger
from passlib.context import CryptContext
from sqlmodel import SQLModel, create_engine

import app.entrypoints.fastapi.run
from app import entrypoints
from app.ports.auth.security_provider.stack_auth_security_provider import StackAuthSecurityProvider
from app.ports.book_providers.google_api_book_provider import GoogleApiBookProvider
from app.business_logic.managers.author_manager import AuthorManager
from app.business_logic.managers.book_manager import BookManager
from app.business_logic.managers.managers import Managers
from app.business_logic.managers.public_book_manager import PublicBookManager
from app.business_logic.managers.tag_collection_manager import TagCollectionManager
from app.business_logic.managers.tag_manager import TagManager
from app.business_logic.managers.user_manager import UserManager
from app.ports.data_access.sql import SqlDataAccess
from app.ports.data_access.stack_auth.stackauth_users_data_access import StackAuthUsersDataAccess
from app.entrypoints.fastapi.config import ServerConfig
from app.logger import setup_logger
from app.stack_auth_client.client import StackAuthClient
from app.stack_auth_client.config import StackAuthConfig

SECRET_KEY = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"  # Change this in production!
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


def _create_managers(db_url: str | None = None) -> Managers:

    db_url = db_url or "sqlite:///./books.db"
    engine = create_engine(db_url, echo=False)
    SQLModel.metadata.create_all(engine)

    password_crypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    data_access = SqlDataAccess(engine, password_crypt_context)
    stack_auth_client = StackAuthClient(StackAuthConfig())
    users_data_access = StackAuthUsersDataAccess(stack_auth_client)
    google_book_provider = GoogleApiBookProvider()

    return Managers(
        books=BookManager(data_access=data_access.books),
        authors=AuthorManager(data_access=data_access.authors),
        tags=TagManager(data_access=data_access.tags),
        tag_collections=TagCollectionManager(data_access=data_access.tag_collections),
        users=UserManager(data_access=users_data_access, security_provider=StackAuthSecurityProvider(stack_auth_client)),
        public_books=PublicBookManager(book_provider=google_book_provider)
    )


if __name__ == "__main__":
    setup_logger()

    logger.debug("Starting Librarian API application")
    entrypoints.fastapi.run.run(
        managers=_create_managers(),
        server_config=ServerConfig(title="Librarian API", host="127.0.0.1", port=8000),
        version="0.1.0"
    )
    logger.info("Librarian API application shutdown")
