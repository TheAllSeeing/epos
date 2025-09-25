from pydantic import BaseModel, Field
from pydantic_extra_types.color import Color

from app.models.base_resource import BaseResource


class TagCollection(BaseModel):
    name: str
    color: Color = Color('#6fbae3')


class TagCollectionResource(BaseResource, TagCollection):
    is_preset: bool = Field(default=False)
