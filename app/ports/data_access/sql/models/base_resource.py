from datetime import datetime

from sqlmodel import Field, SQLModel

class DBBaseResource(SQLModel, table=False):
    id: str = Field(primary_key=True, alias="id")
    is_deleted: bool = Field(index=True)
    created_at: datetime = Field(default_factory=datetime.now, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.now, nullable=False)

class DBBaseUserResource(DBBaseResource):
    user_id: str


