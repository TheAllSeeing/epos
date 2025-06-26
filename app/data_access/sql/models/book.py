from datetime import datetime
from typing import List

from pydantic import HttpUrl
from sqlmodel import Field, SQLModel, Relationship

from app.data_access.sql.models.author import DBAuthor
from app.data_access.sql.models.base_resource import DBBaseResource
from app.data_access.sql.models.tag import DBTag
from app.models.enums import BookStatus

class BookAuthorsLink(SQLModel, table=True):
    book_id: str = Field(foreign_key=f"books.id")
    author_id: str = Field(foreign_key=f"{DBAuthor.__tablename__}.id")

class BookTagLink(SQLModel, table=True):
    book_id: str = Field(foreign_key=f"books.id")
    tag_id: str = Field(foreign_key=f"{DBTag.__tablename__}.id")

class DBBook(DBBaseResource, table=True):
    __tablename__ = 'books'

    title: str
    cover_url: str
    status: BookStatus = BookStatus.TO_READ
    authors: list[DBAuthor] = Relationship(back_populates=DBAuthor.__tablename__, link_model=BookAuthorsLink)
    description: str | None = None
    page_count: int
    current_page: int = 0
    isbn: int | None = None
    publish_date: datetime | None = None
    edition_date: datetime  | None = None
    tags: List[DBTag] = Relationship(back_populates=DBTag.__tablename__, link_model=BookTagLink)
    backmatter_roman: bool = True
    rereading_page: int | None = None