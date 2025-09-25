from typing import Annotated

from contextvars import ContextVar
from fastapi import APIRouter, Depends, Path, HTTPException
from starlette.requests import Request

from app.business_logic.managers.managers import Managers
from app.models.user import UserRole
from app.entrypoints.fastapi.routers.books import BooksRouter
from app.entrypoints.fastapi.routers.authors import AuthorsRouter
from app.entrypoints.fastapi.routers.tag_collections import TagCollectionsRouter
from app.entrypoints.fastapi.routers.tags import TagsRouter



class UserResourcesRouter(APIRouter):
    def __init__(self, managers: Managers, user_context: ContextVar):
        super().__init__()

        books_router = BooksRouter(managers.books, user_context)
        authors_router = AuthorsRouter(managers.authors, user_context)
        tag_collections_router = TagCollectionsRouter(managers.tag_collections, user_context)
        tags_router = TagsRouter(managers.tags, user_context)

        self.include_router(books_router, prefix="/books", tags=["Books"])
        self.include_router(authors_router, prefix='/authors', tags=["Authors"])
        self.include_router(tag_collections_router, prefix='/tag-collections', tags=["Tag Collections"])
        self.include_router(tags_router, prefix='/tags', tags=["Tags"])
