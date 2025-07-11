from pydantic_settings import BaseSettings, SettingsConfigDict

from app.entrypoints.fastapi.config import ServerConfig
from app.ports.book_providers.google_books.config import GoogleBooksConfig
from app.ports.data_access.sql.config import SqlConfig
from app.utils.stack_auth_client.config import StackAuthConfig


class Config(BaseSettings):
    server: ServerConfig
    sql: SqlConfig
    google_books: GoogleBooksConfig
    stack_auth: StackAuthConfig

    model_config = SettingsConfigDict(env_nested_delimiter='__')
