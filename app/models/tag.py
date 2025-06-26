from pydantic import BaseModel

from app.models.base_resource import BaseResource


class Tag(BaseModel):
    name: str
    collection_id: int | None = None


class TagResource(BaseResource, Tag):
    pass