from enum import Enum

from pydantic import BaseModel, PositiveInt

from app.models.base_resource import BaseResource


class Chapter(BaseModel):
    title: str
    section: ChapterSection = ChapterSection.MAINMATTER
    end_page: PositiveInt


class ChapterResource(BaseResource, Chapter):
    pass


class ChapterSection(str, Enum):
    FRONTMATTER = "frontmatter"
    MAINMATTER = "mainmatter"
    BACKMATTER = "backmatter"
