from pydantic import BaseModel

from app.models.base_resource import BaseResource


class TagCollection(BaseModel):
    name: str
    color: str | None = None


class TagCollectionResource(BaseResource, TagCollection):
    pass