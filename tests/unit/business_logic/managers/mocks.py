from datetime import datetime, timedelta
from typing import Dict, Sequence
from unittest.mock import MagicMock
from uuid import uuid4

from app.business_logic.exceptions import ResourceNotFoundException, ConflictException, UnauthorizedAccessException
from app.business_logic.managers.author_manager import AuthorManager
from app.business_logic.managers.book_manager import BookManager
from app.business_logic.managers.tag_collection_manager import TagCollectionManager
from app.business_logic.managers.tag_manager import TagManager
from app.business_logic.managers.user_manager import UserManager
from app.business_logic.user_authorization import UserAuthorization
from app.models.author import Author, AuthorResource
from app.models.book import Book, BookResource
from app.models.chapter import Chapter, ChapterResource
from app.models.tag import Tag, TagResource
from app.models.tag_collection import TagCollection, TagCollectionResource
from app.models.user import UserRole, UserCreationRequest, UserUpdateRequest, UserResource


class MockAuthorManager(AuthorManager):
    """Custom mock implementation of AuthorManager for testing."""

    def __init__(self):
        # Don't call super().__init__() to avoid using a real data access
        self.authors: Dict[str, Dict[str, AuthorResource]] = {}  # user_id -> {id -> resource}
        self._data_access = None  # Required by parent class but not used

    def create(self, user_id: str, author: Author, *, user_auth: UserAuthorization) -> AuthorResource:
        """Create a new author resource."""
        user_auth.validate_allowed_target_user(user_id)
        if user_id not in self.authors:
            self.authors[user_id] = {}

        resource = AuthorResource(
            **author.model_dump(),
            id=str(uuid4()),
            created_at=datetime.now(),
            updated_at=datetime.now(),
            is_deleted=False
        )

        self.authors[user_id][resource.id_] = resource
        return resource

    def update(self, user_id: str, id_: str, author: Author, *, user_auth: UserAuthorization) -> AuthorResource:
        """Update an existing author resource."""
        user_auth.validate_allowed_target_user(user_id)
        existing = self.get(user_id, id_, user_auth=user_auth)

        resource = AuthorResource(
            **author.model_dump(),
            id=existing.id_,
            created_at=existing.created_at,
            updated_at=datetime.now(),
            is_deleted=existing.is_deleted
        )

        self.authors[user_id][id_] = resource
        return resource

    def get(self, user_id: str, id_: str, *, user_auth: UserAuthorization) -> AuthorResource:
        """Get an author resource by ID."""
        user_auth.validate_allowed_target_user(user_id)
        if user_id not in self.authors or id_ not in self.authors[user_id]:
            raise ResourceNotFoundException('Resource not found.', ref=id_)

        return self.authors[user_id][id_]

    def delete(self, user_id: str, id_: str, *, user_auth: UserAuthorization) -> AuthorResource:
        """Mark an author resource as deleted."""
        user_auth.validate_allowed_target_user(user_id)
        author = self.get(user_id, id_, user_auth=user_auth)
        author.is_deleted = True
        return author

    def search(self, user_id: str, *, name: str | None = None, include_deleted: bool = False, user_auth: UserAuthorization) -> Sequence[AuthorResource]:
        """Search for author resources."""
        user_auth.validate_allowed_target_user(user_id)
        result = []
        for user_authors in self.authors.values():
            for author in user_authors.values():
                if not include_deleted and author.is_deleted:
                    continue
                if name is not None and name.lower() not in author.name.lower():
                    continue
                result.append(author)
        return result


class MockBookManager(BookManager):
    """Custom mock implementation of BookManager for testing."""

    def __init__(self):
        # Don't call super().__init__() to avoid using a real data access
        self.books: Dict[str, Dict[str, BookResource]] = {}  # user_id -> {id -> resource}
        self.chapters: Dict[
            str, Dict[str, Dict[str, ChapterResource]]] = {}  # user_id -> book_id -> {chapter_id -> resource}
        self._data_access = None  # Required by parent class but not used

    def create(self, user_id: str, book: Book, *, user_auth: UserAuthorization) -> BookResource:
        """Create a new book resource."""
        user_auth.validate_allowed_target_user(user_id)
        if user_id not in self.books:
            self.books[user_id] = {}

        resource = BookResource(
            **book.model_dump(),
            id=str(uuid4()),
            created_at=datetime.now(),
            updated_at=datetime.now(),
            is_deleted=False
        )

        self.books[user_id][resource.id_] = resource
        return resource

    def update(self, user_id: str, id_: str, book: Book, *, user_auth: UserAuthorization) -> BookResource:
        """Update an existing book resource."""
        user_auth.validate_allowed_target_user(user_id)
        existing = self.get(user_id, id_, user_auth=user_auth)

        resource = BookResource(
            **book.model_dump(),
            id=existing.id_,
            created_at=existing.created_at,
            updated_at=datetime.now(),
            is_deleted=existing.is_deleted
        )

        self.books[user_id][id_] = resource
        return resource

    def get(self, user_id: str, id_: str, *, user_auth: UserAuthorization) -> BookResource:
        """Get a book resource by ID."""
        user_auth.validate_allowed_target_user(user_id)
        if user_id not in self.books or id_ not in self.books[user_id]:
            raise ResourceNotFoundException('Resource not found.', ref=id_)

        book = self.books[user_id][id_]
        if book.is_deleted:
            raise ResourceNotFoundException('Resource not found.', ref=id_)

        return book

    def delete(self, user_id: str, id_: str, *, user_auth: UserAuthorization) -> BookResource:
        """Mark a book resource as deleted."""
        user_auth.validate_allowed_target_user(user_id)
        book = self.get(user_id, id_, user_auth=user_auth)
        book.is_deleted = True
        return book

    def search(self, user_id: str, *, title: str | None = None, status: str | None = None, tag: str | None = None, 
        author: str | None = None, include_deleted: bool = False, user_auth: UserAuthorization) -> Sequence[
        BookResource]:
        """Search for book resources."""
        user_auth.validate_allowed_target_user(user_id)
        result = []
        for user_books in self.books.values():
            for book in user_books.values():
                if not include_deleted and book.is_deleted:
                    continue
                if title is not None and title.lower() not in book.title.lower():
                    continue
                if status is not None and book.status != status:
                    continue
                if tag is not None and tag not in book.tags:
                    continue
                if author is not None and author not in book.authors:
                    continue
                result.append(book)
        return result

    def add_chapter(self, user_id: str, book_id: str, chapter: Chapter, *, user_auth: UserAuthorization) -> ChapterResource:
        """Add a chapter to a book."""
        user_auth.validate_allowed_target_user(user_id)
        book = self.get(user_id, book_id, user_auth=user_auth)
        existing_chapters = self.search_chapters(user_id, book_id, user_auth=user_auth)

        # Validate end page doesn't exceed book's page count
        if chapter.end_page > book.page_count:
            raise ValueError(f"Chapter end page ({chapter.end_page}) exceeds book's page count ({book.page_count})")

        # Check for conflicts with existing chapters
        sorted_chapters = sorted(existing_chapters,
                                 key=lambda ch: (self._section_order(ch.section), ch.end_page))
        previous_end_page = 0
        for existing in sorted_chapters:
            if previous_end_page < chapter.end_page <= existing.end_page:
                raise ValueError(f"Chapter end page conflicts with existing chapter (end page: {existing.end_page})")
            previous_end_page = existing.end_page

        chapter_resource = ChapterResource(
            **chapter.model_dump(),
            id=str(uuid4()),
            created_at=datetime.now(),
            updated_at=datetime.now(),
            is_deleted=False
        )

        if user_id not in self.chapters:
            self.chapters[user_id] = {}
        if book_id not in self.chapters[user_id]:
            self.chapters[user_id][book_id] = {}

        self.chapters[user_id][book_id][chapter_resource.id_] = chapter_resource
        return chapter_resource

    def remove_chapter(self, user_id: str, book_id: str, chapter_id: str, *, user_auth: UserAuthorization) -> ChapterResource:
        """Remove a chapter from a book."""
        user_auth.validate_allowed_target_user(user_id)
        if (user_id not in self.chapters or
                book_id not in self.chapters.get(user_id, {}) or
                chapter_id not in self.chapters[user_id][book_id]):
            raise ResourceNotFoundException('Chapter not found.', ref=chapter_id)

        chapter = self.chapters[user_id][book_id][chapter_id]
        chapter.is_deleted = True
        return chapter

    def search_chapters(self, user_id: str, book_id: str, *, user_auth: UserAuthorization) -> Sequence[ChapterResource]:
        """Get all chapters for a book."""
        user_auth.validate_allowed_target_user(user_id)
        if user_id not in self.chapters or book_id not in self.chapters.get(user_id, {}):
            return []

        chapters = list(self.chapters[user_id][book_id].values())
        chapters = [c for c in chapters if not c.is_deleted]
        return sorted(chapters, key=lambda ch: (self._section_order(ch.section), ch.end_page))


class MockTagManager(TagManager):
    """Custom mock implementation of TagManager for testing."""

    def __init__(self):
        # Don't call super().__init__() to avoid using a real data access
        self.tags: Dict[str, Dict[str, TagResource]] = {}  # user_id -> {id -> resource}
        self._data_access = None  # Required by parent class but not used

    def create(self, user_id: str, tag: Tag, *, user_auth: UserAuthorization) -> TagResource:
        """Create a new tag resource."""
        user_auth.validate_allowed_target_user(user_id)
        if user_id not in self.tags:
            self.tags[user_id] = {}

        resource = TagResource(
            **tag.model_dump(),
            id=str(uuid4()),
            created_at=datetime.now(),
            updated_at=datetime.now(),
            is_deleted=False
        )

        self.tags[user_id][resource.id_] = resource
        return resource

    def update(self, user_id: str, id_: str, tag: Tag, *, user_auth: UserAuthorization) -> TagResource:
        """Update an existing tag resource."""
        user_auth.validate_allowed_target_user(user_id)
        existing = self.get(user_id, id_, user_auth=user_auth)

        resource = TagResource(
            **tag.model_dump(),
            id=existing.id_,
            created_at=existing.created_at,
            updated_at=datetime.now(),
            is_deleted=existing.is_deleted
        )

        self.tags[user_id][id_] = resource
        return resource

    def get(self, user_id: str, id_: str, *, user_auth: UserAuthorization) -> TagResource:
        """Get a tag resource by ID."""
        user_auth.validate_allowed_target_user(user_id)
        if user_id not in self.tags or id_ not in self.tags[user_id]:
            raise ResourceNotFoundException('Tag not found.', ref=id_)

        tag = self.tags[user_id][id_]
        if tag.is_deleted:
            raise ResourceNotFoundException('Tag not found.', ref=id_)

        return tag

    def delete(self, user_id: str, id_: str, *, user_auth: UserAuthorization) -> TagResource:
        """Mark a tag resource as deleted."""
        user_auth.validate_allowed_target_user(user_id)
        tag = self.get(user_id, id_, user_auth=user_auth)
        tag.is_deleted = True
        return tag

    def search(self, user_id: str, *, name: str | None = None, collection_id: int | None = None, include_deleted: bool = False, user_auth: UserAuthorization) -> \
    Sequence[TagResource]:
        user_auth.validate_allowed_target_user(user_id)
        """Search for tag resources."""
        result = []
        for user_tags in self.tags.values():
            for tag in user_tags.values():
                if not include_deleted and tag.is_deleted:
                    continue
                if name is not None and name.lower() not in tag.name.lower():
                    continue
                if collection_id is not None and tag.collection_id != collection_id:
                    continue
                result.append(tag)
        return result


class MockTagCollectionManager(TagCollectionManager):
    """Custom mock implementation of TagCollectionManager for testing."""

    def __init__(self):
        # Don't call super().__init__() to avoid using a real data access
        self.collections: Dict[str, Dict[str, TagCollectionResource]] = {}  # user_id -> {id -> resource}
        self._data_access = None  # Required by parent class but not used

    def create(self, user_id: str, collection: TagCollection, *, user_auth: UserAuthorization) -> TagCollectionResource:
        """Create a new tag collection resource."""
        user_auth.validate_allowed_target_user(user_id)
        if user_id not in self.collections:
            self.collections[user_id] = {}

        resource = TagCollectionResource(
            **collection.model_dump(),
            id=str(uuid4()),
            created_at=datetime.now(),
            updated_at=datetime.now(),
            is_deleted=False
        )

        self.collections[user_id][resource.id_] = resource
        return resource

    def update(self, user_id: str, id_: str, collection: TagCollection, *, user_auth: UserAuthorization) -> TagCollectionResource:
        """Update an existing tag collection resource."""
        user_auth.validate_allowed_target_user(user_id)
        existing = self.get(user_id, id_, user_auth=user_auth)

        resource = TagCollectionResource(
            **collection.model_dump(),
            id=existing.id_,
            created_at=existing.created_at,
            updated_at=datetime.now(),
            is_deleted=existing.is_deleted
        )

        self.collections[user_id][id_] = resource
        return resource

    def get(self, user_id: str, id_: str, *, user_auth: UserAuthorization) -> TagCollectionResource:
        """Get a tag collection resource by ID."""
        user_auth.validate_allowed_target_user(user_id)
        if user_id not in self.collections or id_ not in self.collections[user_id]:
            raise ResourceNotFoundException('Tag collection not found.', ref=id_)

        collection = self.collections[user_id][id_]
        if collection.is_deleted:
            raise ResourceNotFoundException('Tag collection not found.', ref=id_)

        return collection

    def delete(self, user_id: str, id_: str, *, user_auth: UserAuthorization) -> TagCollectionResource:
        """Mark a tag collection resource as deleted."""
        user_auth.validate_allowed_target_user(user_id)
        collection = self.get(user_id, id_, user_auth=user_auth)
        collection.is_deleted = True
        return collection

    def search(self, user_id: str, *, name: str | None = None, include_deleted: bool = False, user_auth: UserAuthorization) -> Sequence[TagCollectionResource]:
        """Search for tag collection resources."""
        user_auth.validate_allowed_target_user(user_id)
        result = []
        for user_collections in self.collections.values():
            for collection in user_collections.values():
                if not include_deleted and collection.is_deleted:
                    continue
                if name is not None and name.lower() not in collection.name.lower():
                    continue
                result.append(collection)
        return result


class MockUserManager(UserManager):
    """Custom mock implementation of UserManager for testing."""

    def __init__(self):
        # Don't call super().__init__() to avoid using a real data access
        self.users: Dict[str, UserResource] = {}
        self._data_access = None  # Required by parent class but not used
        self._authenticator = MagicMock()  # Required by parent class but not used

    def create(self, user_creation_request: UserCreationRequest, *, user_auth: UserAuthorization) -> UserResource:
        """Create a new user."""
        user_auth.validate_allowed_create_users()
        # Check if username or email already exists
        for user in self.users.values():
            if user.username == user_creation_request.username:
                raise ConflictException("Username already exists", conflict_field="username",
                                        conflict_value=user_creation_request.username)
            if user.email == user_creation_request.email:
                raise ConflictException("Email already exists", conflict_field="email",
                                        conflict_value=user_creation_request.email)

        user_id = str(uuid4())
        user = UserResource(
            id=user_id,
            display_name=user_creation_request.username,
            email=user_creation_request.email,
            role=user_creation_request.role,
            sign_up_date=datetime.now(),
            last_login_date=None,
        )

        self.users[user_id] = user
        return user

    def update(self, id_: str, user_update_request: UserUpdateRequest, *, user_auth: UserAuthorization) -> UserResource:
        """Update an existing user."""
        user_auth.validate_allowed_target_user(id_)
        existing = self.get(id_, user_auth=user_auth)

        # Check if username or email already exists
        if user_update_request.username and user_update_request.username != existing.username:
            for user in self.users.values():
                if user.username == user_update_request.username:
                    raise ConflictException("Username already exists", conflict_field="username",
                                            conflict_value=user_update_request.username)

        if user_update_request.email and user_update_request.email != existing.email:
            for user in self.users.values():
                if user.email == user_update_request.email:
                    raise ConflictException("Email already exists", conflict_field="email",
                                            conflict_value=user_update_request.email)

        updated = UserResource(
            id=existing.id,
            email=user_update_request.email,
            role=user_update_request.role,
            display_name=user_update_request.display_name,
            sign_up_date=existing.sign_up_date,
            last_login_date=existing.last_login_date,
        )

        self.users[id_] = updated
        return updated

    def get(self, id_: str, *, user_auth: UserAuthorization) -> UserResource:
        """Get a user by ID."""
        user_auth.validate_allowed_target_user(id_)
        if id_ not in self.users:
            raise ResourceNotFoundException('User not found.', ref=id_)

        return self.users[id_]

    def delete(self, id_: str, *, user_auth: UserAuthorization) -> UserResource:
        user_auth.validate_allowed_target_user(id_)
        user = self.get(id_, user_auth=user_auth)
        user.is_active = False
        return user

    def search(self, *, display_name: str = None, email: str = None, user_auth: UserAuthorization) -> Sequence[
        UserResource]:
        user_auth.validate_allowed_search_users()
        result = []
        for user in self.users.values():
            if display_name is not None and display_name.lower() not in user.display_name.lower():
                continue
            if email is not None and email.lower() not in user.email.lower():
                continue
            result.append(user)
        return result

    def validate_auth(self, access_token: str) -> UserResource:
        if access_token not in self.users:
            self.users[access_token] = UserResource(
                id=access_token,
                email="test@example.com",
                display_name="Testy Test",
                role=UserRole.USER,
                sign_up_date=datetime.now() - timedelta(days=1),
                last_login_date=datetime.now() - timedelta(hours=1),
            )

        return self.users[access_token]


class MockUserAuthorization(UserAuthorization):

    def __init__(self, user_id: str, role: UserRole):
        self.user_id = user_id
        self._role = role

    def validate_allowed_target_user(self, target_user_id: str):
        if self.user_id != target_user_id:
            raise UnauthorizedAccessException('Not allowed', current_user=self.user_id, target_user=target_user_id)

    def validate_allowed_create_users(self):
        if not self._role is UserRole.ADMIN:
            raise UnauthorizedAccessException('Not allowed', current_user=self.user_id)

    def validate_allowed_search_users(self):
        if not self._role is UserRole.ADMIN:
            raise UnauthorizedAccessException('Not allowed', current_user=self.user_id)
