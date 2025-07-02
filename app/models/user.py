from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict


class UserRole(str, Enum):
    USER = "user"
    ADMIN = "admin"


class User(BaseModel):
    role: UserRole
    display_name: str
    email: str

    @property
    def is_admin(self):
        return self.role is UserRole.ADMIN


class UserCreationRequest(User):
    password: str

class UserUpdateRequest(User):
    password: str


class UserResource(User):
    id: str
    sign_up_date: datetime
    last_login_date: datetime | None

    model_config = ConfigDict(from_attributes=True)
