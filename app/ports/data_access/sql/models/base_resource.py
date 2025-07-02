from datetime import datetime

from sqlmodel import Field, SQLModel


class DBBaseResource(SQLModel, table=False):
    user_id: str
    id: str = Field(primary_key=True, alias="id")
    is_deleted: bool = Field(index=True)
    created_at: datetime = Field(default_factory=datetime.now, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.now, nullable=False)