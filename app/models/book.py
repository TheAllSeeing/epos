from datetime import datetime
from typing import List

from pydantic import BaseModel, Field, HttpUrl, model_validator

from app.models.base_resource import BaseResource
from app.models.enums import BookStatus


class Book(BaseModel):
    title: str
    cover_url: HttpUrl
    status: BookStatus = BookStatus.TO_READ
    authors: list[str] = []
    description: str = Field(default_factory=str)
    page_count: int
    current_page: int = 0
    isbn: int | None = None
    publish_date: datetime | None = None
    edition_date: datetime | None = None
    tags: List[str] = Field(default_factory=list)
    backmatter_roman: bool = True
    rereading_page: int | None = None

    @property
    def is_abandoned(self) -> bool:
        """True if the book is not finished but no longer being read."""
        return self.current_page < self.page_count and self.status != BookStatus.READING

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