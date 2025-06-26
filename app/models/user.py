from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import UserRole


class User(BaseModel):
    username: str
    email: str
    password: str
    role: UserRole = UserRole.USER
    is_active: bool = True


class UserCreate(User):
    pass


class UserUpdate(BaseModel):
    username: str | None = None
    email: str | None = None
    password: str | None = None
    role: UserRole | None = None
    is_active: bool | None = None


class UserResource(BaseModel):
    id: str
    username: str
    email: str
    role: UserRole
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)