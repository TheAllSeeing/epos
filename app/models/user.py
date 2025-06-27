from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict


class User(BaseModel):
    username: str
    email: str
    password: str
    role: UserRole = UserRole.USER
    is_active: bool = True


class UserCreationRequest(User):
    username: str
    email: str
    password: str
    role: UserRole = UserRole.USER
    is_active: bool = True


class UserUpdateRequest(BaseModel):
    username: str | None = None
    email: str | None = None
    password: str | None = None
    role: UserRole | None = None
    is_active: bool | None = None


class UserAuthData(BaseModel):
    id: str
    role: UserRole


class UserResource(UserAuthData):
    email: str
    hashed_password: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    username: str

    model_config = ConfigDict(from_attributes=True)


class UserRole(str, Enum):
    USER = "user"
    ADMIN = "admin"
