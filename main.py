

from loguru import logger
from passlib.context import CryptContext
from sqlmodel import SQLModel

import app.entrypoints.fastapi.run
from app import entrypoints
from app.book_providers.google_api_book_provider import GoogleApiBookProvider
from app.business_logic.managers.auth_manager import AuthManager
from app.business_logic.managers.author_manager import AuthorManager
from app.business_logic.managers.book_manager import BookManager
from app.business_logic.managers.managers import Managers
from app.business_logic.managers.public_book_manager import PublicBookManager
from app.business_logic.managers.tag_collection_manager import TagCollectionManager
from app.business_logic.managers.tag_manager import TagManager
from app.business_logic.managers.user_manager import UserManager
from app.auth.user_authenticator.sql_user_authenticator import SqlUserAuthenticator
from app.auth.user_tokenizer.jwt_user_tokenizer import JwtUserTokenizer
from app.data_access.sql.sql_data_access import SqlDataAccess
from app.database import create_engine_instance
from app.entrypoints.fastapi.config import ServerConfig
from app.logger import setup_logger

SECRET_KEY = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"  # Change this in production!
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


def create_managers(db_url: str | None = None) -> Managers:
    engine = create_engine_instance(db_url)
    SQLModel.metadata.create_all(engine)

    password_crypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    data_access = SqlDataAccess(engine, password_crypt_context)
    # Create authenticator and tokenizer
    user_authenticator = SqlUserAuthenticator(data_access=data_access.users, password_crypt_context=password_crypt_context)
    user_tokenizer = JwtUserTokenizer(
        secret_key=SECRET_KEY,
        algorithm=ALGORITHM,
        access_token_expire_minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    # Create book providers
    google_book_provider = GoogleApiBookProvider()

    return Managers(
        books=BookManager(data_access=data_access.books),
        authors=AuthorManager(data_access=data_access.authors),
        tags=TagManager(data_access=data_access.tags),
        tag_collections=TagCollectionManager(data_access=data_access.tag_collections),
        users=UserManager(data_access=data_access.users, authenticator=user_authenticator),
        auth=AuthManager(authenticator=user_authenticator, tokenizer=user_tokenizer),
        public_books=PublicBookManager(book_provider=google_book_provider)
    )


if __name__ == "__main__":
    setup_logger()

    logger.debug("Starting Librarian API application")
    entrypoints.fastapi.run.run(
        managers=create_managers(),
        server_config=ServerConfig(title="Librarian API", host="127.0.0.1", port=8000),
        version="0.1.0"
    )
    logger.info("Librarian API application shutdown")
