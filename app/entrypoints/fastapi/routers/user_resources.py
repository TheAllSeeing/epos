from typing import Annotated

from fastapi import APIRouter, Depends, Path, HTTPException
from starlette.requests import Request

from app.business_logic.managers.managers import Managers
from app.models.user import UserRole
from app.entrypoints.fastapi.routers.books import BooksRouter
from app.entrypoints.fastapi.routers.authors import AuthorsRouter
from app.entrypoints.fastapi.routers.tag_collections import TagCollectionsRouter
from app.entrypoints.fastapi.routers.tags import TagsRouter


async def get_user_id(user_id: str = Path(..., description="The ID of the user")):
    """Dependency to extract the user_id from the path parameter."""
    return user_id


class UserResourcesRouter(APIRouter):
    """Router that includes all resource routers prefixed with the resource name."""

    def __init__(self, managers: Managers):
        super().__init__()

        # Create the resource routers
        books_router = BooksRouter(managers.books)
        authors_router = AuthorsRouter(managers.authors)
        tag_collections_router = TagCollectionsRouter(managers.tag_collections)
        tags_router = TagsRouter(managers.tags)

        # Add the user_id dependency to all routes
        for router in [books_router, authors_router, tag_collections_router, tags_router]:
            for route in router.routes:
                route.dependencies.append(Depends(get_user_id))

        # Include all resource routers with their respective prefixes
        self.include_router(books_router, prefix="/books", tags=["Books"])
        self.include_router(authors_router, prefix='/authors', tags=["Authors"])
        self.include_router(tag_collections_router, prefix='/tag_collections', tags=["Tag Collections"])
        self.include_router(tags_router, prefix='/tags', tags=["Tags"])

    def _validate_allowed_operation(self, user_id: Annotated[str, Path()], request: Request):
        if user_id != request.state.user.id and request.state.user.role is not UserRole.ADMIN:
            raise HTTPException(status_code=403, detail="Not allowed")
