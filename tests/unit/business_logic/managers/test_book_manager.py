from datetime import datetime
from unittest.mock import patch
from uuid import uuid4

import pytest
from pydantic import UUID4

from app.business_logic.exceptions import ResourceNotFoundException
from app.business_logic.managers.book_manager import BookManager
from app.models.book import Book, BookStatus
from app.models.chapter import Chapter, ChapterSection
from tests.unit.data_access.mocks import MockBooksDataAccess


@pytest.fixture
def mock_books_data_access():
    """Create a mock books data access."""
    return MockBooksDataAccess()


@pytest.fixture
def book_manager(mock_books_data_access):
    """Create a book manager with a mock data access."""
    return BookManager(mock_books_data_access)


@pytest.fixture
def book():
    """Create a test book."""
    return Book(
        title="Test Book",
        status=BookStatus.READING,
        cover_url="https://example.com/cover.jpg",
        page_count=200
    )


@pytest.fixture
def chapter():
    """Create a test chapter."""
    return Chapter(
        title="Test Chapter",
        section=ChapterSection.MAINMATTER,
        end_page=50
    )


class TestBookManager:
    """Tests for BookManager."""

    def test_create_book(self, book_manager, book, user_id, user_auth):
        """Test creating a book."""
        # Act
        with patch('uuid.uuid4', return_value=uuid4()):
            created = book_manager.create(user_id, book, user_auth=user_auth)

        # Assert
        assert created.title == book.title
        assert created.status == book.status
        assert created.is_deleted == False
        assert isinstance(created.id_, str)
        assert isinstance(created.created_at, datetime)
        assert isinstance(created.updated_at, datetime)

    def test_get_book(self, book_manager, book, user_id, user_auth):
        """Test getting a book."""
        # Arrange
        created = book_manager.create(user_id, book, user_auth=user_auth)

        # Act
        retrieved = book_manager.get(user_id, created.id_, user_auth=user_auth)

        # Assert
        assert retrieved.id_ == created.id_
        assert retrieved.title == created.title
        assert retrieved.status == created.status

    def test_get_nonexistent_book(self, book_manager, user_id, user_auth):
        """Test getting a non-existent book."""
        # Act & Assert
        with pytest.raises(ResourceNotFoundException):
            book_manager.get(user_id, "nonexistent-id", user_auth=user_auth)

    def test_update_book(self, book_manager, book, user_id, user_auth):
        """Test updating a book."""
        # Arrange
        created = book_manager.create(user_id, book, user_auth=user_auth)
        updated_book = Book(
            title="Updated Book Title",
            status=BookStatus.FINISHED,
            cover_url="https://example.com/updated-cover.jpg",
            page_count=300
        )

        # Act
        updated = book_manager.update(user_id, created.id_, updated_book, user_auth=user_auth)

        # Assert
        assert updated.id_ == created.id_
        assert updated.title == "Updated Book Title"
        assert updated.status == BookStatus.FINISHED
        assert updated.created_at == created.created_at
        assert updated.updated_at > created.updated_at

    def test_delete_book(self, book_manager, book, user_id, user_auth):
        """Test deleting a book."""
        # Arrange
        created = book_manager.create(user_id, book, user_auth=user_auth)

        # Act
        deleted = book_manager.delete(user_id, created.id_, user_auth=user_auth)

        # Assert
        assert deleted.id_ == created.id_
        assert deleted.is_deleted == True

    def test_search_books(self, book_manager, user_id, user_auth):
        """Test searching for books."""
        # Arrange
        book1 = Book(
            title="The Great Adventure",
            status=BookStatus.READING,
            cover_url="https://example.com/adventure.jpg",
            page_count=300
        )
        book2 = Book(
            title="Mystery Novel",
            status=BookStatus.FINISHED,
            cover_url="https://example.com/mystery.jpg",
            page_count=250
        )
        book_manager.create(user_id, book1, user_auth=user_auth)
        book_manager.create(user_id, book2, user_auth=user_auth)

        # Act & Assert
        # Search by title
        results = book_manager.search(user_id, title="Great", user_auth=user_auth)
        assert len(results) == 1
        assert results[0].title == "The Great Adventure"

        results = book_manager.search(user_id, title="Mystery", user_auth=user_auth)
        assert len(results) == 1
        assert results[0].title == "Mystery Novel"

        # Search by status
        results = book_manager.search(user_id, status=BookStatus.READING, user_auth=user_auth)
        assert len(results) == 1
        assert results[0].title == "The Great Adventure"

        results = book_manager.search(user_id, status=BookStatus.FINISHED, user_auth=user_auth)
        assert len(results) == 1
        assert results[0].title == "Mystery Novel"

        # Search with non-matching title
        results = book_manager.search(user_id, title="Nonexistent", user_auth=user_auth)
        assert len(results) == 0

        # Search all books
        results = book_manager.search(user_id, user_auth=user_auth)
        assert len(results) == 2

    def test_add_chapter(self, book_manager, book, chapter, user_id, user_auth):
        """Test adding a chapter to a book."""
        # Arrange
        created_book = book_manager.create(user_id, book, user_auth=user_auth)

        # Act
        added_chapter = book_manager.add_chapter(user_id, created_book.id_, chapter, user_auth=user_auth)

        # Assert
        UUID4(added_chapter.id_)
        assert added_chapter.title == chapter.title
        assert added_chapter.section == chapter.section
        assert added_chapter.end_page == chapter.end_page
        assert isinstance(added_chapter.created_at, datetime)
        assert isinstance(added_chapter.updated_at, datetime)
        assert added_chapter.is_deleted == False

    def test_get_chapters(self, book_manager, book, chapter, user_id, user_auth):
        """Test getting chapters from a book."""
        # Arrange
        created_book = book_manager.create(user_id, book, user_auth=user_auth)
        book_manager.add_chapter(user_id, created_book.id_, chapter, user_auth=user_auth)

        # Act
        chapters = book_manager.search_chapters(user_id, created_book.id_, user_auth=user_auth)

        # Assert
        assert len(chapters) == 1
        assert chapters[0].title == chapter.title
        assert chapters[0].section == chapter.section
        assert chapters[0].end_page == chapter.end_page

    def test_remove_chapter(self, book_manager, book, chapter, user_id, user_auth):
        """Test removing a chapter from a book."""
        # Arrange
        created_book = book_manager.create(user_id, book, user_auth=user_auth)
        added_chapter = book_manager.add_chapter(user_id, created_book.id_, chapter, user_auth=user_auth)

        # Act
        removed_chapter = book_manager.remove_chapter(user_id, created_book.id_, added_chapter.id_, user_auth=user_auth)

        # Assert
        assert removed_chapter.id_ == added_chapter.id_
        assert removed_chapter.is_deleted == True

        # Verify it's not included in get_chapters
        chapters = book_manager.search_chapters(user_id, created_book.id_, user_auth=user_auth)
        assert len(chapters) == 0
