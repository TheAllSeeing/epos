from datetime import datetime
from typing import List
from uuid import uuid4

from sqlmodel import Field, SQLModel, Relationship

from app.models.book import BookStatus
from app.ports.data_access.sql.models.author import DBAuthor
from app.ports.data_access.sql.models.base_resource import DBBaseUserResource
from app.ports.data_access.sql.models.http_url import NullableSqlHttpUrl
from app.ports.data_access.sql.models.tag import DBTag

BOOKS_TABLE_NAME = 'books'

CASCADE_LIST_MODIFICATION_CONFIG = {"cascade": "all, delete-orphan", "single_parent": True}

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

class DBBook(DBBaseUserResource, table=True):
    __tablename__ = BOOKS_TABLE_NAME

    title: str
    cover_url: NullableSqlHttpUrl = None
    status: BookStatus = BookStatus.TO_READ
    authors: list[DBBookAuthorsLink] = Relationship(back_populates='book', sa_relationship_kwargs=CASCADE_LIST_MODIFICATION_CONFIG)
    description: str | None = None
    page_count: int
    current_page: int = 0
    isbn: str | None = None
    publish_date: datetime | None = None
    edition_date: datetime  | None = None
    tags: List[DBBookTagLink] = Relationship(back_populates='book', sa_relationship_kwargs=CASCADE_LIST_MODIFICATION_CONFIG)
    backmatter_roman: bool = True
    rereading_page: int | None = None
