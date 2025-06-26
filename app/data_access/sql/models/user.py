from datetime import datetime

from sqlmodel import Field, SQLModel

from app.models.enums import UserRole


class DBUser(SQLModel, table=True):
    __tablename__ = 'users'

    id: str = Field(primary_key=True)
    username: str = Field(unique=True, index=True)
    email: str = Field(unique=True, index=True)
    hashed_password: str
    role: UserRole = Field(default=UserRole.USER)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.now, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.now, nullable=False)