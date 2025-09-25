from datetime import datetime
from enum import Enum
from typing import List

from pydantic import BaseModel, Field, HttpUrl, model_validator, computed_field

from app.models.base_resource import BaseResource


class BookStatus(str, Enum):
    TO_READ = "to_read"
    READING = "reading"
    FINISHED = "finished"


class Book(BaseModel):
    title: str
    cover_url: HttpUrl | None
    status: BookStatus = BookStatus.TO_READ
    authors: list[str] = []
    description: str = Field(default_factory=str)
    page_count: int
    current_page: int = 0
    isbn: str | None = None
    publish_date: datetime | None = None
    edition_date: datetime | None = None
    tags: List[str] = Field(default_factory=list)
    backmatter_roman: bool = True
    rereading_page: int | None = None

    @computed_field
    @property
    def is_abandoned(self) -> bool:
        """True if the book is not finished but no longer being read."""
        return self.current_page < self.page_count and self.status != BookStatus.READING

    @computed_field
    @property
    def is_reread(self) -> bool:
        """True if the user is rereading the book."""
        return self.rereading_page is not None

    @model_validator(mode='after')
    def validate_current_page_and_status(self):
        """Validate status based on page progress."""
        if self.current_page > self.page_count:
            raise ValueError("Current page cannot exceed page count")
        if self.current_page == self.page_count and self.status != BookStatus.FINISHED:
            raise ValueError("Status must be 'finished' if current_page equals page_count")
        return self


class BookResource(BaseResource, Book):
    pass
