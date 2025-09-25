from pydantic import BaseModel
from pydantic_extra_types.color import Color


class PresetTagUserAdditionRequest(BaseModel):
    collection_id: str | None = None

class PresetTagCollectionUserAdditionRequest(BaseModel):
    color: Color | None = None
    tags: list[str] | None = None