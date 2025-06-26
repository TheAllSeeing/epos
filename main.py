

from sqlmodel import SQLModel
from loguru import logger

from app import entrypoints
from app.business_logic.managers.author_manager import AuthorManager
from app.business_logic.managers.book_manager import BookManager
from app.business_logic.managers.managers import Managers
from app.business_logic.managers.tag_collection_manager import TagCollectionManager
from app.business_logic.managers.tag_manager import TagManager
from app.business_logic.managers.user_manager import UserManager
from app.data_access.sql.sql_data_access import SqlDataAccess
from app.database import create_engine_instance
from app.entrypoints.fastapi.config import ServerConfig
from app.logger import setup_logger
import app.entrypoints.fastapi.run


def create_managers(db_url: str | None = None) -> Managers:
    engine = create_engine_instance(db_url)
    SQLModel.metadata.create_all(engine)
    data_access = SqlDataAccess(engine)
    return Managers(
        books=BookManager(data_access=data_access.books),
        authors=AuthorManager(data_access=data_access.authors),
        tags=TagManager(data_access=data_access.tags),
        tag_collections=TagCollectionManager(data_access=data_access.tag_collections),
        users=UserManager(data_access=data_access.users)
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
