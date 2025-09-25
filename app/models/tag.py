from pydantic import BaseModel, Field

from app.models.base_resource import BaseResource


class Tag(BaseModel):
    name: str
    collection_id: str


class TagResource(BaseResource, Tag):
    is_preset: bool = Field(default=False)
