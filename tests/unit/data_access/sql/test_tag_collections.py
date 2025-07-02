import pytest
from datetime import datetime
from uuid import uuid4

from app.data_access.sql.tag_collections import TagCollectionsSQLDataAccess
from app.models.tag_collection import TagCollectionResource
from app.business_logic.exceptions import ResourceNotFoundException


@pytest.fixture
def tag_collections_data_access(in_memory_db_engine):
    """Create a TagCollectionsSQLDataAccess instance with an in-memory database."""
    return TagCollectionsSQLDataAccess(in_memory_db_engine)


@pytest.fixture
def tag_collection_resource():
    """Create a test tag collection resource."""
    return TagCollectionResource(
        id=str(uuid4()),
        name="Test Collection",
        color="#FF5733",
        created_at=datetime.now(),
        updated_at=datetime.now(),
        is_deleted=False
    )


class TestTagCollectionsSQLDataAccess:
    """Tests for TagCollectionsSQLDataAccess."""

    def test_create_tag_collection(self, tag_collections_data_access, tag_collection_resource, user_id):
        """Test creating a tag collection."""
        # Act
        created = tag_collections_data_access.create(user_id, tag_collection_resource)
        
        # Assert
        assert created.id_ == tag_collection_resource.id_
        assert created.name == tag_collection_resource.name
        assert created.color == tag_collection_resource.color
        assert created.is_deleted == False
        
        # Verify it can be retrieved
        retrieved = tag_collections_data_access.get(user_id, tag_collection_resource.id_)
        assert retrieved.id_ == tag_collection_resource.id_
        assert retrieved.name == tag_collection_resource.name
        assert retrieved.color == tag_collection_resource.color

    def test_get_nonexistent_tag_collection(self, tag_collections_data_access, user_id):
        """Test getting a non-existent tag collection."""
        # Act & Assert
        with pytest.raises(ResourceNotFoundException):
            tag_collections_data_access.get(user_id, "nonexistent-id")

    def test_update_tag_collection(self, tag_collections_data_access, tag_collection_resource, user_id):
        """Test updating a tag collection."""
        # Arrange
        created = tag_collections_data_access.create(user_id, tag_collection_resource)
        
        # Act
        updated_resource = TagCollectionResource(
            id=created.id_,
            name="Updated Collection Name",
            color="#33FF57",
            created_at=created.created_at,
            updated_at=datetime.now(),
            is_deleted=created.is_deleted
        )
        updated = tag_collections_data_access.update(user_id, created.id_, updated_resource)
        
        # Assert
        assert updated.id_ == created.id_
        assert updated.name == "Updated Collection Name"
        assert updated.color == "#33FF57"
        
        # Verify it was updated in the database
        retrieved = tag_collections_data_access.get(user_id, created.id_)
        assert retrieved.name == "Updated Collection Name"
        assert retrieved.color == "#33FF57"

    def test_delete_tag_collection(self, tag_collections_data_access, tag_collection_resource, user_id):
        """Test deleting a tag collection."""
        # Arrange
        created = tag_collections_data_access.create(user_id, tag_collection_resource)
        
        # Act
        deleted = tag_collections_data_access.delete(user_id, created.id_)
        
        # Assert
        assert deleted.id_ == created.id_
        assert deleted.is_deleted == True
        
        # Verify it's marked as deleted in the database
        with pytest.raises(ResourceNotFoundException):
            tag_collections_data_access.get(user_id, created.id_)
        
        # But it should be retrievable if we include deleted resources
        results = tag_collections_data_access.search(user_id, include_deleted=True)
        deleted_collections = [c for c in results if c.id_ == created.id_]
        assert len(deleted_collections) == 1
        assert deleted_collections[0].is_deleted == True

    def test_search_tag_collections(self, tag_collections_data_access, user_id):
        """Test searching for tag collections."""
        # Arrange
        collection1 = TagCollectionResource(
            id=str(uuid4()),
            name="Programming Languages",
            color="#FF5733",
            created_at=datetime.now(),
            updated_at=datetime.now(),
            is_deleted=False
        )
        collection2 = TagCollectionResource(
            id=str(uuid4()),
            name="Frameworks",
            color="#33FF57",
            created_at=datetime.now(),
            updated_at=datetime.now(),
            is_deleted=False
        )
        tag_collections_data_access.create(user_id, collection1)
        tag_collections_data_access.create(user_id, collection2)
        
        # Act & Assert
        # Search by name
        results = tag_collections_data_access.search(user_id, name="Program")
        assert len(results) == 1
        assert results[0].name == "Programming Languages"
        
        results = tag_collections_data_access.search(user_id, name="Frame")
        assert len(results) == 1
        assert results[0].name == "Frameworks"
        
        # Search with non-matching name
        results = tag_collections_data_access.search(user_id, name="Nonexistent")
        assert len(results) == 0
        
        # Delete a collection and verify it's not included in search results
        tag_collections_data_access.delete(user_id, collection1.id_)
        results = tag_collections_data_access.search(user_id)
        assert len(results) == 1
        assert results[0].name == "Frameworks"
        
        # But it should be included if we include deleted resources
        results = tag_collections_data_access.search(user_id, include_deleted=True)
        assert len(results) == 2