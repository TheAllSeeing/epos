from datetime import datetime
from typing import List
from uuid import uuid4, UUID

from pydantic import HttpUrl, field_serializer
from pydantic.v1 import UUID4
from sqlmodel import Field, SQLModel, Relationship

from app.ports.data_access.sql.models.author import DBAuthor
from app.ports.data_access.sql.models.base_resource import DBBaseResource
from app.ports.data_access.sql.models.http_url import SqlHttpUrl
from app.ports.data_access.sql.models.tag import DBTag
from app.models.book import BookStatus

BOOKS_TABLE_NAME = 'books'

class DBBookAuthorsLink(SQLModel, table=True):
    __tablename__ = 'book_authors'

    id: str = Field(default_factory=lambda: str(uuid4()), primary_key=True)
    book_id: str = Field(foreign_key=f'{BOOKS_TABLE_NAME}.id')
    book: 'DBBook' = Relationship(back_populates='authors')
    author_id: str = Field(foreign_key=f"{DBAuthor.__tablename__}.id")

class DBBookTagLink(SQLModel, table=True):
    __tablename__ = 'book_tags'

    id: str = Field(default_factory=lambda: str(uuid4()), primary_key=True)
    book_id: str = Field(foreign_key=f'{BOOKS_TABLE_NAME}.id')
    book: 'DBBook' = Relationship(back_populates='tags')
    tag_id: str = Field(foreign_key=f"{DBTag.__tablename__}.id")

class DBBook(DBBaseResource, table=True):
    __tablename__ = BOOKS_TABLE_NAME

    title: str
    cover_url: SqlHttpUrl
    status: BookStatus = BookStatus.TO_READ
    authors: list[DBBookAuthorsLink] = Relationship(back_populates='book')
    description: str | None = None
    page_count: int
    current_page: int = 0
    isbn: int | None = None
    publish_date: datetime | None = None
    edition_date: datetime  | None = None
    tags: List[DBBookTagLink] = Relationship(back_populates='book')
    backmatter_roman: bool = True
    rereading_page: int | None = None
