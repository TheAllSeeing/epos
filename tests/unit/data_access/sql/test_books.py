import pytest
from datetime import datetime
from uuid import uuid4

from app.ports.data_access.sql import BooksSqlDataAccess
from app.models.book import BookResource, BookStatus
from app.models.chapter import ChapterResource, ChapterSection
from app.business_logic.exceptions import ResourceNotFoundException


@pytest.fixture
def books_data_access(in_memory_db_engine):
    """Create a BooksSqlDataAccess instance with an in-memory database."""
    return BooksSqlDataAccess(in_memory_db_engine)


@pytest.fixture
def book_resource():
    """Create a test book resource."""
    return BookResource(
        id=str(uuid4()),
        title="Test Book",
        status=BookStatus.READING,
        cover_url="https://example.com/cover.jpg",
        page_count=200,
        created_at=datetime.now(),
        updated_at=datetime.now(),
        is_deleted=False
    )


@pytest.fixture
def chapter_resource():
    """Create a test chapter resource."""
    return ChapterResource(
        id=str(uuid4()),
        title="Test Chapter",
        section=ChapterSection.MAINMATTER,
        end_page=50,
        created_at=datetime.now(),
        updated_at=datetime.now(),
        is_deleted=False
    )


class TestBooksSqlDataAccess:
    """Tests for BooksSqlDataAccess."""

    def test_create_book(self, books_data_access, book_resource, user_id):
        """Test creating a book."""
        # Act
        created = books_data_access.create(user_id, book_resource)

        # Assert
        assert created.id_ == book_resource.id_
        assert created.title == book_resource.title
        assert created.status == book_resource.status
        assert created.is_deleted == False

        # Verify it can be retrieved
        retrieved = books_data_access.get(user_id, book_resource.id_)
        assert retrieved.id_ == book_resource.id_
        assert retrieved.title == book_resource.title

    def test_get_nonexistent_book(self, books_data_access, user_id):
        """Test getting a non-existent book."""
        # Act & Assert
        with pytest.raises(ResourceNotFoundException):
            books_data_access.get(user_id, "nonexistent-id")

    def test_update_book(self, books_data_access, book_resource, user_id):
        """Test updating a book."""
        # Arrange
        created = books_data_access.create(user_id, book_resource)

        # Act
        updated_resource = BookResource(
            id=created.id_,
            title="Updated Book Title",
            status=BookStatus.FINISHED,
            cover_url="https://example.com/updated-coverenums.jpg",
            page_count=300,
            created_at=created.created_at,
            updated_at=datetime.now(),
            is_deleted=created.is_deleted
        )
        updated = books_data_access.update(user_id, created.id_, updated_resource)

        # Assert
        assert updated.id_ == created.id_
        assert updated.title == "Updated Book Title"
        assert updated.status == BookStatus.FINISHED

        # Verify it was updated in the database
        retrieved = books_data_access.get(user_id, created.id_)
        assert retrieved.title == "Updated Book Title"
        assert retrieved.status == BookStatus.FINISHED

    def test_delete_book(self, books_data_access, book_resource, user_id):
        """Test deleting a book."""
        # Arrange
        created = books_data_access.create(user_id, book_resource)

        # Act
        deleted = books_data_access.delete(user_id, created.id_)

        # Assert
        assert deleted.id_ == created.id_
        assert deleted.is_deleted == True

        # Verify it's marked as deleted in the database
        with pytest.raises(ResourceNotFoundException):
            books_data_access.get(user_id, created.id_)

        # But it should be retrievable if we include deleted resources
        results = books_data_access.search(user_id, include_deleted=True)
        deleted_books = [b for b in results if b.id_ == created.id_]
        assert len(deleted_books) == 1
        assert deleted_books[0].is_deleted == True

    def test_search_books(self, books_data_access, user_id):
        """Test searching for books."""
        # Arrange
        book1 = BookResource(
            id=str(uuid4()),
            title="The Great Adventure",
            status=BookStatus.READING,
            cover_url="https://example.com/adventure.jpg",
            page_count=300,
            created_at=datetime.now(),
            updated_at=datetime.now(),
            is_deleted=False
        )
        book2 = BookResource(
            id=str(uuid4()),
            title="Mystery Novel",
            status=BookStatus.FINISHED,
            cover_url="https://example.com/mystery.jpg",
            page_count=250,
            created_at=datetime.now(),
            updated_at=datetime.now(),
            is_deleted=False
        )
        books_data_access.create(user_id, book1)
        books_data_access.create(user_id, book2)

        # Act & Assert
        # Search by title
        results = books_data_access.search(user_id, title="Great")
        assert len(results) == 1
        assert results[0].title == "The Great Adventure"

        results = books_data_access.search(user_id, title="Mystery")
        assert len(results) == 1
        assert results[0].title == "Mystery Novel"

        # Search by status
        results = books_data_access.search(user_id, status=BookStatus.READING)
        assert len(results) == 1
        assert results[0].title == "The Great Adventure"

        results = books_data_access.search(user_id, status=BookStatus.FINISHED)
        assert len(results) == 1
        assert results[0].title == "Mystery Novel"

        # Search with non-matching title
        results = books_data_access.search(user_id, title="Nonexistent")
        assert len(results) == 0

        # Delete a book and verify it's not included in search results
        books_data_access.delete(user_id, book1.id_)
        results = books_data_access.search(user_id)
        assert len(results) == 1
        assert results[0].title == "Mystery Novel"

        # But it should be included if we include deleted resources
        results = books_data_access.search(user_id, include_deleted=True)
        assert len(results) == 2

    def test_add_and_get_chapters(self, books_data_access, book_resource, chapter_resource, user_id):
        """Test adding and getting chapters."""
        # Arrange
        book = books_data_access.create(user_id, book_resource)

        # Act - Add chapter
        added_chapter = books_data_access.add_chapter(user_id, book.id_, chapter_resource)

        # Assert
        assert added_chapter.id_ == chapter_resource.id_
        assert added_chapter.title == chapter_resource.title
        assert added_chapter.section == chapter_resource.section
        assert added_chapter.end_page == chapter_resource.end_page

        # Act - Get chapters
        chapters = books_data_access.get_chapters(user_id, book.id_)

        # Assert
        assert len(chapters) == 1
        assert chapters[0].id_ == chapter_resource.id_
        assert chapters[0].title == chapter_resource.title
        assert chapters[0].section == chapter_resource.section
        assert chapters[0].end_page == chapter_resource.end_page

    def test_remove_chapter(self, books_data_access, book_resource, chapter_resource, user_id):
        """Test removing a chapter."""
        # Arrange
        book = books_data_access.create(user_id, book_resource)
        books_data_access.add_chapter(user_id, book.id_, chapter_resource)

        # Act
        removed_chapter = books_data_access.remove_chapter(user_id, book.id_, chapter_resource.id_)

        # Assert
        assert removed_chapter.id_ == chapter_resource.id_
        assert removed_chapter.is_deleted == True

        # Verify it's not included in get_chapters
        chapters = books_data_access.get_chapters(user_id, book.id_)
        assert len(chapters) == 0

        # But it should be included if we include deleted resources
        chapters = books_data_access.get_chapters(user_id, book.id_, include_deleted=True)
        assert len(chapters) == 1
        assert chapters[0].is_deleted == True
