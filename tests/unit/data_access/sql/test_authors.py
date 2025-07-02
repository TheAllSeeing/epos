import pytest
from datetime import datetime
from uuid import uuid4

from app.data_access.sql.authors import AuthorsSQLDataAccess
from app.models.author import AuthorResource
from app.business_logic.exceptions import ResourceNotFoundException


@pytest.fixture
def authors_data_access(in_memory_db_engine):
    """Create an AuthorsSQLDataAccess instance with an in-memory database."""
    return AuthorsSQLDataAccess(in_memory_db_engine)


@pytest.fixture
def author_resource():
    """Create a test author resource."""
    return AuthorResource(
        id=str(uuid4()),
        name="Test Author",
        created_at=datetime.now(),
        updated_at=datetime.now(),
        is_deleted=False
    )


class TestAuthorsSQLDataAccess:
    """Tests for AuthorsSQLDataAccess."""

    def test_create_author(self, authors_data_access, author_resource, user_id):
        """Test creating an author."""
        # Act
        created = authors_data_access.create(user_id, author_resource)
        
        # Assert
        assert created.id_ == author_resource.id_
        assert created.name == author_resource.name
        assert created.is_deleted == False
        
        # Verify it can be retrieved
        retrieved = authors_data_access.get(user_id, author_resource.id_)
        assert retrieved.id_ == author_resource.id_
        assert retrieved.name == author_resource.name

    def test_get_nonexistent_author(self, authors_data_access, user_id):
        """Test getting a non-existent author."""
        # Act & Assert
        with pytest.raises(ResourceNotFoundException):
            authors_data_access.get(user_id, "nonexistent-id")

    def test_update_author(self, authors_data_access, author_resource, user_id):
        """Test updating an author."""
        # Arrange
        created = authors_data_access.create(user_id, author_resource)
        
        # Act
        updated_resource = AuthorResource(
            id=created.id_,
            name="Updated Author Name",
            created_at=created.created_at,
            updated_at=datetime.now(),
            is_deleted=created.is_deleted
        )
        updated = authors_data_access.update(user_id, created.id_, updated_resource)
        
        # Assert
        assert updated.id_ == created.id_
        assert updated.name == "Updated Author Name"
        
        # Verify it was updated in the database
        retrieved = authors_data_access.get(user_id, created.id_)
        assert retrieved.name == "Updated Author Name"

    def test_delete_author(self, authors_data_access, author_resource, user_id):
        """Test deleting an author."""
        # Arrange
        created = authors_data_access.create(user_id, author_resource)
        
        # Act
        deleted = authors_data_access.delete(user_id, created.id_)
        
        # Assert
        assert deleted.id_ == created.id_
        assert deleted.is_deleted == True
        
        # Verify it's marked as deleted in the database
        with pytest.raises(ResourceNotFoundException):
            authors_data_access.get(user_id, created.id_)
        
        # But it should be retrievable if we include deleted resources
        results = authors_data_access.search(user_id, include_deleted=True)
        deleted_authors = [a for a in results if a.id_ == created.id_]
        assert len(deleted_authors) == 1
        assert deleted_authors[0].is_deleted == True

    def test_search_authors(self, authors_data_access, user_id):
        """Test searching for authors."""
        # Arrange
        author1 = AuthorResource(
            id=str(uuid4()),
            name="John Doe",
            created_at=datetime.now(),
            updated_at=datetime.now(),
            is_deleted=False
        )
        author2 = AuthorResource(
            id=str(uuid4()),
            name="Jane Smith",
            created_at=datetime.now(),
            updated_at=datetime.now(),
            is_deleted=False
        )
        authors_data_access.create(user_id, author1)
        authors_data_access.create(user_id, author2)
        
        # Act & Assert
        # Search by name
        results = authors_data_access.search(user_id, name="John")
        assert len(results) == 1
        assert results[0].name == "John Doe"
        
        results = authors_data_access.search(user_id, name="Jane")
        assert len(results) == 1
        assert results[0].name == "Jane Smith"
        
        # Search with partial name
        results = authors_data_access.search(user_id, name="J")
        assert len(results) == 2
        
        # Search with non-matching name
        results = authors_data_access.search(user_id, name="Nonexistent")
        assert len(results) == 0
        
        # Delete an author and verify it's not included in search results
        authors_data_access.delete(user_id, author1.id_)
        results = authors_data_access.search(user_id)
        assert len(results) == 1
        assert results[0].name == "Jane Smith"
        
        # But it should be included if we include deleted resources
        results = authors_data_access.search(user_id, include_deleted=True)
        assert len(results) == 2