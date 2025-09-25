from enum import Enum

from pydantic import BaseModel, PositiveInt

from app.models.base_resource import BaseResource


class ChapterSection(str, Enum):
    FRONTMATTER = "frontmatter"
    MAINMATTER = "mainmatter"
    BACKMATTER = "backmatter"


class Chapter(BaseModel):
    title: str
    section: ChapterSection = ChapterSection.MAINMATTER
    end_page: PositiveInt


# Deprecated, should be replaced with Chapter
class ChapterResource(Chapter):
    pass
