from datetime import datetime, timedelta
from typing import Dict, List, Sequence, Optional
from unittest.mock import MagicMock
from uuid import uuid4

from app.auth.user_authenticator.user_authenticator import UserAuthenticator
from app.auth.user_tokenizer.user_tokenizer import UserTokenizer
from app.business_logic.exceptions import ResourceNotFoundException, ConflictException
from app.business_logic.managers.auth_manager import AuthManager
from app.business_logic.managers.author_manager import AuthorManager
from app.business_logic.managers.book_manager import BookManager
from app.business_logic.managers.tag_collection_manager import TagCollectionManager
from app.business_logic.managers.tag_manager import TagManager
from app.business_logic.managers.user_manager import UserManager
from app.models.auth import TokenData, Token
from app.models.author import Author, AuthorResource
from app.models.book import Book, BookResource, BookStatus
from app.models.chapter import Chapter, ChapterResource
from app.models.enums import ChapterSection
from app.models.tag import Tag, TagResource
from app.models.tag_collection import TagCollection, TagCollectionResource
from app.models.user import UserAuthData, User, UserRole, UserCreationRequest, UserUpdateRequest, UserResource


class MockAuthorManager(AuthorManager):
    """Custom mock implementation of AuthorManager for testing."""

    def __init__(self):
        # Don't call super().__init__() to avoid using a real data access
        self.authors: Dict[str, Dict[str, AuthorResource]] = {}  # user_id -> {id -> resource}
        self._data_access = None  # Required by parent class but not used

    def create(self, user_id: str, author: Author) -> AuthorResource:
        """Create a new author resource."""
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

    def update(self, user_id: str, id_: str, author: Author) -> AuthorResource:
        """Update an existing author resource."""
        existing = self.get(user_id, id_)

        resource = AuthorResource(
            **author.model_dump(),
            id=existing.id_,
            created_at=existing.created_at,
            updated_at=datetime.now(),
            is_deleted=existing.is_deleted
        )

        self.authors[user_id][id_] = resource
        return resource

    def get(self, user_id: str, id_: str) -> AuthorResource:
        """Get an author resource by ID."""
        if user_id not in self.authors or id_ not in self.authors[user_id]:
            raise ResourceNotFoundException('Resource not found.', ref=id_)

        return self.authors[user_id][id_]

    def delete(self, user_id: str, id_: str) -> AuthorResource:
        """Mark an author resource as deleted."""
        author = self.get(user_id, id_)
        author.is_deleted = True
        return author

    def search(self, *, name: str | None = None, include_deleted: bool = False) -> Sequence[AuthorResource]:
        """Search for author resources."""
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
        self.chapters: Dict[str, Dict[str, Dict[str, ChapterResource]]] = {}  # user_id -> book_id -> {chapter_id -> resource}
        self._data_access = None  # Required by parent class but not used

    def create(self, user_id: str, book: Book) -> BookResource:
        """Create a new book resource."""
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

    def update(self, user_id: str, id_: str, book: Book) -> BookResource:
        """Update an existing book resource."""
        existing = self.get(user_id, id_)

        resource = BookResource(
            **book.model_dump(),
            id=existing.id_,
            created_at=existing.created_at,
            updated_at=datetime.now(),
            is_deleted=existing.is_deleted
        )

        self.books[user_id][id_] = resource
        return resource

    def get(self, user_id: str, id_: str) -> BookResource:
        """Get a book resource by ID."""
        if user_id not in self.books or id_ not in self.books[user_id]:
            raise ResourceNotFoundException('Resource not found.', ref=id_)

        book = self.books[user_id][id_]
        if book.is_deleted:
            raise ResourceNotFoundException('Resource not found.', ref=id_)

        return book

    def delete(self, user_id: str, id_: str) -> BookResource:
        """Mark a book resource as deleted."""
        book = self.get(user_id, id_)
        book.is_deleted = True
        return book

    def search(self, *, title: str | None = None, status: str | None = None, include_deleted: bool = False) -> Sequence[BookResource]:
        """Search for book resources."""
        result = []
        for user_books in self.books.values():
            for book in user_books.values():
                if not include_deleted and book.is_deleted:
                    continue
                if title is not None and title.lower() not in book.title.lower():
                    continue
                if status is not None and book.status != status:
                    continue
                result.append(book)
        return result

    def add_chapter(self, user_id: str, book_id: str, chapter: Chapter) -> ChapterResource:
        """Add a chapter to a book."""
        book = self.get(user_id, book_id)
        existing_chapters = self.get_chapters(user_id, book_id)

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

    def remove_chapter(self, user_id: str, book_id: str, chapter_id: str) -> ChapterResource:
        """Remove a chapter from a book."""
        if (user_id not in self.chapters or 
            book_id not in self.chapters.get(user_id, {}) or 
            chapter_id not in self.chapters[user_id][book_id]):
            raise ResourceNotFoundException('Chapter not found.', ref=chapter_id)

        chapter = self.chapters[user_id][book_id][chapter_id]
        chapter.is_deleted = True
        return chapter

    def get_chapters(self, user_id: str, book_id: str) -> Sequence[ChapterResource]:
        """Get all chapters for a book."""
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

    def create(self, user_id: str, tag: Tag) -> TagResource:
        """Create a new tag resource."""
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

    def update(self, user_id: str, id_: str, tag: Tag) -> TagResource:
        """Update an existing tag resource."""
        existing = self.get(user_id, id_)

        resource = TagResource(
            **tag.model_dump(),
            id=existing.id_,
            created_at=existing.created_at,
            updated_at=datetime.now(),
            is_deleted=existing.is_deleted
        )

        self.tags[user_id][id_] = resource
        return resource

    def get(self, user_id: str, id_: str) -> TagResource:
        """Get a tag resource by ID."""
        if user_id not in self.tags or id_ not in self.tags[user_id]:
            raise ResourceNotFoundException('Tag not found.', ref=id_)

        tag = self.tags[user_id][id_]
        if tag.is_deleted:
            raise ResourceNotFoundException('Tag not found.', ref=id_)

        return tag

    def delete(self, user_id: str, id_: str) -> TagResource:
        """Mark a tag resource as deleted."""
        tag = self.get(user_id, id_)
        tag.is_deleted = True
        return tag

    def search(self, *, name: str | None = None, collection_id: int | None = None, include_deleted: bool = False) -> Sequence[TagResource]:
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

    def create(self, user_id: str, collection: TagCollection) -> TagCollectionResource:
        """Create a new tag collection resource."""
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

    def update(self, user_id: str, id_: str, collection: TagCollection) -> TagCollectionResource:
        """Update an existing tag collection resource."""
        existing = self.get(user_id, id_)

        resource = TagCollectionResource(
            **collection.model_dump(),
            id=existing.id_,
            created_at=existing.created_at,
            updated_at=datetime.now(),
            is_deleted=existing.is_deleted
        )

        self.collections[user_id][id_] = resource
        return resource

    def get(self, user_id: str, id_: str) -> TagCollectionResource:
        """Get a tag collection resource by ID."""
        if user_id not in self.collections or id_ not in self.collections[user_id]:
            raise ResourceNotFoundException('Tag collection not found.', ref=id_)

        collection = self.collections[user_id][id_]
        if collection.is_deleted:
            raise ResourceNotFoundException('Tag collection not found.', ref=id_)

        return collection

    def delete(self, user_id: str, id_: str) -> TagCollectionResource:
        """Mark a tag collection resource as deleted."""
        collection = self.get(user_id, id_)
        collection.is_deleted = True
        return collection

    def search(self, *, name: str | None = None, include_deleted: bool = False) -> Sequence[TagCollectionResource]:
        """Search for tag collection resources."""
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

    def create(self, user_creation_request: UserCreationRequest) -> UserResource:
        """Create a new user."""
        # Check if username or email already exists
        for user in self.users.values():
            if user.username == user_creation_request.username:
                raise ConflictException("Username already exists", conflict_field="username", conflict_value=user_creation_request.username)
            if user.email == user_creation_request.email:
                raise ConflictException("Email already exists", conflict_field="email", conflict_value=user_creation_request.email)

        user_id = str(uuid4())
        user = UserResource(
            id=user_id,
            username=user_creation_request.username,
            email=user_creation_request.email,
            hashed_password=user_creation_request.password,  # In a real implementation, this would be hashed
            is_active=True,
            role=user_creation_request.role,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )

        self.users[user_id] = user
        return user

    def update(self, id_: str, user_update: UserUpdateRequest) -> UserResource:
        """Update an existing user."""
        existing = self.get(id_)

        # Check if username or email already exists
        if user_update.username and user_update.username != existing.username:
            for user in self.users.values():
                if user.username == user_update.username:
                    raise ConflictException("Username already exists", conflict_field="username", conflict_value=user_update.username)

        if user_update.email and user_update.email != existing.email:
            for user in self.users.values():
                if user.email == user_update.email:
                    raise ConflictException("Email already exists", conflict_field="email", conflict_value=user_update.email)

        updated = UserResource(
            id=existing.id,
            username=user_update.username or existing.username,
            email=user_update.email or existing.email,
            hashed_password=existing.hashed_password,
            role=user_update.role or existing.role,
            is_active=user_update.is_active if user_update.is_active is not None else existing.is_active,
            created_at=existing.created_at,
            updated_at=datetime.now()
        )

        self.users[id_] = updated
        return updated

    def get(self, id_: str) -> UserResource:
        """Get a user by ID."""
        if id_ not in self.users:
            raise ResourceNotFoundException('User not found.', ref=id_)

        return self.users[id_]

    def get_by_username(self, username: str) -> UserResource:
        """Get a user by username."""
        for user in self.users.values():
            if user.username == username:
                return user

        raise ResourceNotFoundException('User not found.', ref=username)

    def delete(self, id_: str) -> UserResource:
        """Delete a user."""
        user = self.get(id_)
        user.is_active = False
        return user

    def search(self, *, username: str = None, email: str = None, include_deleted: bool = False) -> Sequence[UserResource]:
        """Search for users."""
        result = []
        for user in self.users.values():
            if not include_deleted and not user.is_active:
                continue
            if username is not None and username.lower() not in user.username.lower():
                continue
            if email is not None and email.lower() not in user.email.lower():
                continue
            result.append(user)
        return result


class MockAuthManager(AuthManager):
    """Custom mock implementation of AuthManager for testing."""

    def __init__(self):
        # Don't call super().__init__() to avoid using a real authenticator and tokenizer
        self.users: Dict[str, UserResource] = {}
        self.tokens: Dict[str, TokenData] = {}
        self._authenticator = MagicMock()  # Required by parent class but not used
        self._tokenizer = MagicMock()  # Required by parent class but not used

    def authenticate(self, username: str, password: str) -> UserResource:
        """Authenticate a user with username and password."""
        # In a real implementation, this would check the password against the hashed password
        for user in self.users.values():
            if user.username == username:
                return user

        # For testing purposes, create a test user if none exists
        user_id = "test-user-id"
        if user_id not in self.users:
            self.users[user_id] = UserResource(
                id=user_id,
                username="testuser",
                email="test@example.com",
                hashed_password="password",
                is_active=True,
                role=UserRole.USER,
                created_at=datetime.now(),
                updated_at=datetime.now()
            )

        return self.users[user_id]

    def create_access_token(self, user: UserResource, expires_delta: Optional[timedelta] = None) -> Token:
        """Create an access token for a user."""
        expiration = int((datetime.now() + (expires_delta or timedelta(minutes=30))).timestamp())

        token_data = TokenData(
            sub=user.id,
            exp=expiration,
            role=user.role
        )

        token = "test-access-token"
        self.tokens[token] = token_data

        return Token(access_token=token, token_type="bearer")

    def validate_token(self, token: str) -> UserAuthData:
        """Validate a token and extract the user data."""
        # For testing purposes, always return a valid user
        return UserAuthData(
            id="test-user-id",
            role=UserRole.USER
        )
