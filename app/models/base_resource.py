from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict


class BaseResource(BaseModel):
    id_: str = Field(alias="id")
    is_deleted: bool = False
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)