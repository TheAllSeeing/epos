from pydantic import BaseModel, PositiveInt

from app.models.base_resource import BaseResource
from app.models.enums import ChapterSection


class Chapter(BaseModel):
    title: str
    section: ChapterSection = ChapterSection.MAINMATTER
    end_page: PositiveInt


class ChapterResource(BaseResource, Chapter):
    pass