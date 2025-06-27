from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, HttpUrl

class PublicBook(BaseModel):
    """Model representing a public book from an external API."""
    id: str
    title: str
    authors: List[str] = Field(default_factory=list)
    description: str = Field(default_factory=str)
    page_count: int | None = None
    isbn: str | None = None
    publish_date: datetime | None = None
    cover_url: HttpUrl | None = None
    publisher: str | None = None

class PublicBookResource(PublicBook):
    """Resource model for public books."""
    pass