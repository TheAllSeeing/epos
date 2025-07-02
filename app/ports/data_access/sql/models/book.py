from datetime import datetime
from typing import List
from uuid import uuid4

from pydantic import HttpUrl, field_serializer
from sqlmodel import Field, SQLModel, Relationship

from app.ports.data_access.sql.models.author import DBAuthor
from app.ports.data_access.sql.models.base_resource import DBBaseResource
from app.ports.data_access.sql.models.http_url import SqlHttpUrl
from app.ports.data_access.sql.models.tag import DBTag
from app.models.book import BookStatus


class BookAuthorsLink(SQLModel, table=True):
    __tablename__ = 'book_authors'

    id: str = Field(default=uuid4, primary_key=True)
    books: str = Field(foreign_key=f"books.id")
    authors: str = Field(foreign_key=f"{DBAuthor.__tablename__}.id")

class BookTagLink(SQLModel, table=True):
    __tablename__ = 'book_tags'

    id: str = Field(default=uuid4, primary_key=True)
    book_id: str = Field(foreign_key=f"books.id")
    tag_id: str = Field(foreign_key=f"{DBTag.__tablename__}.id")

class DBBook(DBBaseResource, table=True):
    __tablename__ = 'books'

    title: str
    cover_url: SqlHttpUrl
    status: BookStatus = BookStatus.TO_READ
    authors: list[DBAuthor] = Relationship(link_model=BookAuthorsLink)
    description: str | None = None
    page_count: int
    current_page: int = 0
    isbn: int | None = None
    publish_date: datetime | None = None
    edition_date: datetime  | None = None
    tags: List[DBTag] = Relationship(link_model=BookTagLink)
    backmatter_roman: bool = True
    rereading_page: int | None = None

    @field_serializer('cover_url')
    @classmethod
    def ensure_str_cover_url(cls, url: HttpUrl):
        return str(url)