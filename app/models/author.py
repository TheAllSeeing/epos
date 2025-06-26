from pydantic import BaseModel

from app.models.base_resource import BaseResource


class Author(BaseModel):
    name: str


class AuthorResource(BaseResource, Author):
    pass