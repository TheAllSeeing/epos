from datetime import datetime
from unittest.mock import patch
from uuid import uuid4

import pytest

from app.business_logic.exceptions import ResourceNotFoundException
from app.business_logic.managers.author_manager import AuthorManager
from app.models.author import Author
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

    def test_create_author(self, author_manager, author, user_id, user_auth):
        """Test creating an author."""
        # Act
        created = author_manager.create(user_id, author, user_auth=user_auth)

        # Assert
        assert created.name == author.name
        assert created.is_deleted == False
        assert isinstance(created.id_, str)
        assert isinstance(created.created_at, datetime)
        assert isinstance(created.updated_at, datetime)

    def test_get_author(self, author_manager, author, user_id, user_auth):
        """Test getting an author."""
        # Arrange
        created = author_manager.create(user_id, author, user_auth=user_auth)

        # Act
        retrieved = author_manager.get(user_id, created.id_, user_auth=user_auth)

        # Assert
        assert retrieved.id_ == created.id_
        assert retrieved.name == created.name

    def test_get_nonexistent_author(self, author_manager, user_id, user_auth):
        """Test getting a non-existent author."""
        # Act & Assert
        with pytest.raises(ResourceNotFoundException):
            author_manager.get(user_id, "nonexistent-id", user_auth=user_auth)

    def test_update_author(self, author_manager, author, user_id, user_auth):
        """Test updating an author."""
        # Arrange
        created = author_manager.create(user_id, author, user_auth=user_auth)
        updated_author = Author(name="Updated Author Name")

        # Act
        updated = author_manager.update(user_id, created.id_, updated_author, user_auth=user_auth)

        # Assert
        assert updated.id_ == created.id_
        assert updated.name == "Updated Author Name"
        assert updated.created_at == created.created_at
        assert updated.updated_at > created.updated_at

    def test_delete_author(self, author_manager, author, user_id, user_auth):
        """Test deleting an author."""
        # Arrange
        created = author_manager.create(user_id, author, user_auth=user_auth)

        # Act
        deleted = author_manager.delete(user_id, created.id_, user_auth=user_auth)

        # Assert
        assert deleted.id_ == created.id_
        assert deleted.is_deleted == True

    def test_search_authors(self, author_manager, user_id, user_auth):
        """Test searching for authors."""
        # Arrange
        author1 = Author(name="John Doe")
        author2 = Author(name="Jane Smith")
        author_manager.create(user_id, author1, user_auth=user_auth)
        author_manager.create(user_id, author2, user_auth=user_auth)

        # Act & Assert
        # Search by name
        results = author_manager.search(user_id, name="John", user_auth=user_auth)
        assert len(results) == 1
        assert results[0].name == "John Doe"

        results = author_manager.search(user_id, name="Jane", user_auth=user_auth)
        assert len(results) == 1
        assert results[0].name == "Jane Smith"

        # Search with partial name
        results = author_manager.search(user_id, name="J", user_auth=user_auth)
        assert len(results) == 2

        # Search with non-matching name
        results = author_manager.search(user_id, name="Nonexistent", user_auth=user_auth)
        assert len(results) == 0

        # Search all authors
        results = author_manager.search(user_id, user_auth=user_auth)
        assert len(results) == 2
