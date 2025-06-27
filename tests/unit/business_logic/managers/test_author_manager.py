import pytest
from datetime import datetime
from unittest.mock import patch
from uuid import uuid4

from app.business_logic.managers.author_manager import AuthorManager
from app.models.author import Author, AuthorResource
from app.business_logic.exceptions import ResourceNotFoundException
from tests.unit.data_access.mocks import MockAuthorsDataAccess


@pytest.fixture
def mock_authors_data_access():
    """Create a mock authors data access."""
    return MockAuthorsDataAccess()


@pytest.fixture
def author_manager(mock_authors_data_access):
    """Create an author manager with a mock data access."""
    return AuthorManager(mock_authors_data_access)


@pytest.fixture
def author():
    """Create a test author."""
    return Author(name="Test Author")


class TestAuthorManager:
    """Tests for AuthorManager."""

    def test_create_author(self, author_manager, author, user_id):
        """Test creating an author."""
        # Act
        with patch('uuid.uuid4', return_value=uuid4()):
            created = author_manager.create(user_id, author)

        # Assert
        assert created.name == author.name
        assert created.is_deleted == False
        assert isinstance(created.id_, str)
        assert isinstance(created.created_at, datetime)
        assert isinstance(created.updated_at, datetime)

    def test_get_author(self, author_manager, author, user_id):
        """Test getting an author."""
        # Arrange
        created = author_manager.create(user_id, author)

        # Act
        retrieved = author_manager.get(user_id, created.id_)

        # Assert
        assert retrieved.id_ == created.id_
        assert retrieved.name == created.name

    def test_get_nonexistent_author(self, author_manager, user_id):
        """Test getting a non-existent author."""
        # Act & Assert
        with pytest.raises(ResourceNotFoundException):
            author_manager.get(user_id, "nonexistent-id")

    def test_update_author(self, author_manager, author, user_id):
        """Test updating an author."""
        # Arrange
        created = author_manager.create(user_id, author)
        updated_author = Author(name="Updated Author Name")

        # Act
        updated = author_manager.update(user_id, created.id_, updated_author)

        # Assert
        assert updated.id_ == created.id_
        assert updated.name == "Updated Author Name"
        assert updated.created_at == created.created_at
        assert updated.updated_at > created.updated_at

    def test_delete_author(self, author_manager, author, user_id):
        """Test deleting an author."""
        # Arrange
        created = author_manager.create(user_id, author)

        # Act
        deleted = author_manager.delete(user_id, created.id_)

        # Assert
        assert deleted.id_ == created.id_
        assert deleted.is_deleted == True

    def test_search_authors(self, author_manager, user_id):
        """Test searching for authors."""
        # Arrange
        author1 = Author(name="John Doe")
        author2 = Author(name="Jane Smith")
        author_manager.create(user_id, author1)
        author_manager.create(user_id, author2)

        # Act & Assert
        # Search by name
        results = author_manager.search(name="John")
        assert len(results) == 1
        assert results[0].name == "John Doe"

        results = author_manager.search(name="Jane")
        assert len(results) == 1
        assert results[0].name == "Jane Smith"

        # Search with partial name
        results = author_manager.search(name="J")
        assert len(results) == 2

        # Search with non-matching name
        results = author_manager.search(name="Nonexistent")
        assert len(results) == 0

        # Search all authors
        results = author_manager.search()
        assert len(results) == 2
