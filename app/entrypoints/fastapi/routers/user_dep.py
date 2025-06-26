from typing import Annotated

from fastapi.params import Depends
from starlette.requests import Request


def get_current_user(request: Request):
    return request.state.user

UserId = Annotated[str, Depends()]