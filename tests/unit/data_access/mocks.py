from datetime import datetime
from typing import Dict, Sequence
from uuid import uuid4

from app.business_logic.exceptions import ResourceNotFoundException
from app.ports.data_access.base.authors import AuthorsDataAccess
from app.ports.data_access.base.books import BooksDataAccess
from app.ports.data_access.base.tag_collections import TagCollectionsDataAccess
from app.ports.data_access.base.tags import TagsDataAccess
from app.ports.data_access.base.users import UsersDataAccess
from app.models.author import AuthorResource
from app.models.book import BookResource
from app.models.chapter import ChapterResource
from app.models.tag import TagResource
from app.models.tag_collection import TagCollectionResource
from app.models.user import User, UserResource, UserCreationRequest


class MockAuthorsDataAccess(AuthorsDataAccess):
    """Mock implementation of AuthorsDataAccess for testing."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.authors: Dict[str, Dict[str, AuthorResource]] = {}  # user_id -> {id -> resource}

    def create(self, user_id: str, instance: AuthorResource) -> AuthorResource:
        if user_id not in self.authors:
            self.authors[user_id] = {}
        self.authors[user_id][instance.id_] = instance
        return instance

    def get(self, user_id: str, id_: str) -> AuthorResource:
        try:
            return self.authors[user_id][id_]
        except KeyError:
            raise ResourceNotFoundException('Resource not found.', ref=id_)

    def update(self, user_id: str, id_: str, updated_instance: AuthorResource) -> AuthorResource:
        if user_id in self.authors and id_ in self.authors[user_id]:
            self.authors[user_id][id_] = updated_instance
            return updated_instance
        raise ResourceNotFoundException('Resource not found.', ref=id_)

    def delete(self, user_id: str, id_: str) -> AuthorResource:
        if user_id in self.authors and id_ in self.authors[user_id]:
            author = self.authors[user_id][id_]
            author.is_deleted = True
            return author
        raise ResourceNotFoundException('Resource not found.', ref=id_)

    def search(self, user_id: str, *, include_deleted: bool = False, name: str | None = None) -> Sequence[
        AuthorResource]:
        if user_id not in self.authors:
            raise ResourceNotFoundException('No such user', ref=user_id)

        result = []
        for author in self.authors[user_id].values():
            if not include_deleted and author.is_deleted:
                continue
            if name is not None and name.lower() not in author.name.lower():
                continue
            result.append(author)
        return result


class MockBooksDataAccess(BooksDataAccess):
    """Mock implementation of BooksDataAccess for testing."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.books: Dict[str, Dict[str, BookResource]] = {}  # user_id -> {id -> resource}
        self.chapters: Dict[
            str, Dict[str, Dict[int, ChapterResource]]] = {}  # user_id -> book_id -> {chapter_id -> resource}

    def create(self, user_id: str, instance: BookResource) -> BookResource:
        if user_id not in self.books:
            self.books[user_id] = {}
        self.books[user_id][instance.id_] = instance
        return instance

    def get(self, user_id: str, id_: str) -> BookResource:
        book = self.books.get(user_id, {}).get(id_)
        if book is None:
            raise ResourceNotFoundException('Resource not found.', ref=id_)
        return book

    def update(self, user_id: str, id_: str, updated_instance: BookResource) -> BookResource:
        if user_id in self.books and id_ in self.books[user_id]:
            self.books[user_id][id_] = updated_instance
            return updated_instance
        raise ResourceNotFoundException('Resource not found.', ref=id_)

    def delete(self, user_id: str, id_: str) -> BookResource:
        if user_id in self.books and id_ in self.books[user_id]:
            book = self.books[user_id][id_]
            book.is_deleted = True
            return book
        raise ResourceNotFoundException('Resource not found.', ref=id_)

    def search(self, user_id: str, *, include_deleted: bool = False, title: str | None = None,
               status: str | None = None, tag: str | None = None, author: str | None = None) -> Sequence[BookResource]:
        if user_id not in self.books:
            raise ResourceNotFoundException('No such user', ref=user_id)

        result = []
        for book in self.books[user_id].values():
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

    def get_chapters(self, user_id: str, book_id: str, include_deleted: bool = False) -> Sequence[ChapterResource]:
        if user_id not in self.chapters or book_id not in self.chapters.get(user_id, {}):
            return []

        chapters = list(self.chapters[user_id][book_id].values())
        if not include_deleted:
            chapters = [c for c in chapters if not c.is_deleted]
        return chapters

    def add_chapter(self, user_id: str, book_id: str, chapter: ChapterResource) -> ChapterResource:
        if user_id not in self.chapters:
            self.chapters[user_id] = {}
        if book_id not in self.chapters[user_id]:
            self.chapters[user_id][book_id] = {}

        self.chapters[user_id][book_id][chapter.id_] = chapter
        return chapter

    def remove_chapter(self, user_id: str, book_id: str, chapter_id: int) -> ChapterResource:
        if (user_id in self.chapters and
                book_id in self.chapters.get(user_id, {}) and
                chapter_id in self.chapters[user_id][book_id]):
            chapter = self.chapters[user_id][book_id][chapter_id]
            chapter.is_deleted = True
            return chapter
        raise ResourceNotFoundException('Chapter not found.', ref=chapter_id)


class MockUsersDataAccess(UsersDataAccess):
    """Mock implementation of UsersDataAccess for testing."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.users: Dict[str, User] = {}

    def create(self, user_creation_request: UserCreationRequest) -> UserResource:
        user_id = str(uuid4())
        user = UserResource(
            id=user_id,
            email=user_creation_request.email,
            role=user_creation_request.role,
            display_name=user_creation_request.display_name,
            sign_up_date=datetime.now(),
            last_login_date=None
        )
        self.users[user_id] = user
        return user

    def get(self, id_: str) -> User:
        user = self.users.get(id_)
        if user is None:
            raise ResourceNotFoundException('User not found.', ref=id_)
        return user

    def get_by_username(self, username: str) -> User:
        for user in self.users.values():
            if user.username == username:
                return user
        raise ResourceNotFoundException('User not found.', ref=username)

    def get_by_email(self, email: str) -> User:
        for user in self.users.values():
            if user.email == email:
                return user
        raise ResourceNotFoundException('User not found.', ref=email)

    def update(self, id_: str, update_request: User) -> User:
        if id_ in self.users:
            self.users[id_] = update_request
            return update_request
        raise ResourceNotFoundException('User not found.', ref=id_)

    def delete(self, id_: str) -> User:
        if id_ in self.users:
            user = self.users[id_]
            user.is_active = False
            return user
        raise ResourceNotFoundException('User not found.', ref=id_)

    def search(self, *, email: str = None, display_name: str = None) -> Sequence[User]:
        """Search for users."""
        result = []
        for user in self.users.values():
            if email is not None and email.lower() not in user.email.lower():
                continue
            if display_name is not None and display_name.lower() not in user.display_name.lower():
                continue
            result.append(user)
        return result


class MockTagsDataAccess(TagsDataAccess):
    """Mock implementation of TagsDataAccess for testing."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.tags: Dict[str, Dict[str, TagResource]] = {}  # user_id -> {id -> resource}

    def create(self, user_id: str, instance: TagResource) -> TagResource:
        if user_id not in self.tags:
            self.tags[user_id] = {}
        self.tags[user_id][instance.id_] = instance
        return instance

    def get(self, user_id: str, id_: str) -> TagResource:
        tag = self.tags.get(user_id, {}).get(id_)
        if tag is None:
            raise ResourceNotFoundException('Tag not found.', ref=id_)
        return tag

    def update(self, user_id: str, id_: str, updated_instance: TagResource) -> TagResource:
        if user_id in self.tags and id_ in self.tags[user_id]:
            self.tags[user_id][id_] = updated_instance
            return updated_instance
        raise ResourceNotFoundException('Tag not found.', ref=id_)

    def delete(self, user_id: str, id_: str) -> TagResource:
        if user_id in self.tags and id_ in self.tags[user_id]:
            tag = self.tags[user_id][id_]
            tag.is_deleted = True
            return tag
        raise ResourceNotFoundException('Tag not found.', ref=id_)

    def search(self, user_id: str, *, include_deleted: bool = False, name: str | None = None,
               collection_id: int | None = None) -> Sequence[TagResource]:
        if user_id not in self.tags:
            raise ResourceNotFoundException('No such user', ref=user_id)

        result = []
        for tag in self.tags[user_id].values():
            if not include_deleted and tag.is_deleted:
                continue
            if name is not None and name.lower() not in tag.name.lower():
                continue
            if collection_id is not None and tag.collection_id != collection_id:
                continue
            result.append(tag)
        return result


class MockTagCollectionsDataAccess(TagCollectionsDataAccess):
    """Mock implementation of TagCollectionsDataAccess for testing."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.collections: Dict[str, Dict[str, TagCollectionResource]] = {}  # user_id -> {id -> resource}

    def create(self, user_id: str, instance: TagCollectionResource) -> TagCollectionResource:
        if user_id not in self.collections:
            self.collections[user_id] = {}
        self.collections[user_id][instance.id_] = instance
        return instance

    def get(self, user_id: str, id_: str) -> TagCollectionResource:
        collection = self.collections.get(user_id, {}).get(id_)
        if collection is None:
            raise ResourceNotFoundException('Tag collection not found.', ref=id_)
        return collection

    def update(self, user_id: str, id_: str, updated_instance: TagCollectionResource) -> TagCollectionResource:
        if user_id in self.collections and id_ in self.collections[user_id]:
            self.collections[user_id][id_] = updated_instance
            return updated_instance
        raise ResourceNotFoundException('Tag collection not found.', ref=id_)

    def delete(self, user_id: str, id_: str) -> TagCollectionResource:
        if user_id in self.collections and id_ in self.collections[user_id]:
            collection = self.collections[user_id][id_]
            collection.is_deleted = True
            return collection
        raise ResourceNotFoundException('Tag collection not found.', ref=id_)

    def search(self, user_id: str, *, include_deleted: bool = False, name: str | None = None) -> Sequence[
        TagCollectionResource]:
        if user_id not in self.collections:
            raise ResourceNotFoundException('No such user', ref=user_id)

        result = []
        for collection in self.collections[user_id].values():
            if not include_deleted and collection.is_deleted:
                continue
            if name is not None and name.lower() not in collection.name.lower():
                continue
            result.append(collection)
        return result
