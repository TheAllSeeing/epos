from sqlmodel import Field, SQLModel

from app.ports.data_access.sql.models.base_resource import DBBaseUserResource
from app.models.chapter import ChapterSection


class DBChapter(SQLModel, table=True):
    __tablename__ = 'chapters'

    id: str = Field(primary_key=True)
    book_id: str = Field(foreign_key=f"books.id")
    title: str
    section: ChapterSection = Field(default=ChapterSection.MAINMATTER)
    end_page: int