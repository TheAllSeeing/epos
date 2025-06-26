from typing import Annotated

from fastapi.params import Depends
from starlette.requests import Request

from app.models.user import User

def _get_current_user(request: Request) -> User:
    return request.state.user


CurrentUser = Annotated[User, Depends(_get_current_user)]