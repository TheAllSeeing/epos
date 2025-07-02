from sqlmodel import Field

from app.ports.data_access.sql.models.base_resource import DBBaseResource
from app.models.chapter import ChapterSection


class DBChapter(DBBaseResource, table=True):
    __tablename__ = 'chapters'

    book_id: str = Field(foreign_key=f"books.id")
    title: str
    section: ChapterSection = Field(default=ChapterSection.MAINMATTER)
    end_page: int