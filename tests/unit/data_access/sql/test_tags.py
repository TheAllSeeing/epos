import pytest
from datetime import datetime
from uuid import uuid4

from app.ports.data_access.sql import TagsSqlDataAccess
from app.models.tag import TagResource
from app.business_logic.exceptions import ResourceNotFoundException


@pytest.fixture
def tags_data_access(in_memory_db_engine):
    """Create a TagsSqlDataAccess instance with an in-memory database."""
    return TagsSqlDataAccess(in_memory_db_engine)


@pytest.fixture
def tag_resource():
    """Create a test tag resource."""
    return TagResource(
        id=str(uuid4()),
        name="Test Tag",
        collection_id='b',
        created_at=datetime.now(),
        updated_at=datetime.now(),
        is_deleted=False
    )


class TestTagsSqlDataAccess:
    """Tests for TagsSqlDataAccess."""

    def test_create_tag(self, tags_data_access, tag_resource, user_id):
        """Test creating a tag."""
        # Act
        created = tags_data_access.create(user_id, tag_resource)
        
        # Assert
        assert created.id_ == tag_resource.id_
        assert created.name == tag_resource.name
        assert created.collection_id == tag_resource.collection_id
        assert created.is_deleted == False
        
        # Verify it can be retrieved
        retrieved = tags_data_access.get(user_id, tag_resource.id_)
        assert retrieved.id_ == tag_resource.id_
        assert retrieved.name == tag_resource.name
        assert retrieved.collection_id == tag_resource.collection_id

    def test_get_nonexistent_tag(self, tags_data_access, user_id):
        """Test getting a non-existent tag."""
        # Act & Assert
        with pytest.raises(ResourceNotFoundException):
            tags_data_access.get(user_id, "nonexistent-id")

    def test_update_tag(self, tags_data_access, tag_resource, user_id):
        """Test updating a tag."""
        # Arrange
        created = tags_data_access.create(user_id, tag_resource)
        
        # Act
        updated_resource = TagResource(
            id=created.id_,
            name="Updated Tag Name",
            collection_id='a',
            created_at=created.created_at,
            updated_at=datetime.now(),
            is_deleted=created.is_deleted
        )
        updated = tags_data_access.update(user_id, created.id_, updated_resource)
        
        # Assert
        assert updated.id_ == created.id_
        assert updated.name == "Updated Tag Name"
        assert updated.collection_id == 'a'
        
        # Verify it was updated in the database
        retrieved = tags_data_access.get(user_id, created.id_)
        assert retrieved.name == "Updated Tag Name"
        assert retrieved.collection_id == 'a'

    def test_delete_tag(self, tags_data_access, tag_resource, user_id):
        """Test deleting a tag."""
        # Arrange
        created = tags_data_access.create(user_id, tag_resource)
        
        # Act
        deleted = tags_data_access.delete(user_id, created.id_)
        
        # Assert
        assert deleted.id_ == created.id_
        assert deleted.is_deleted == True
        
        # Verify it's marked as deleted in the database
        with pytest.raises(ResourceNotFoundException):
            tags_data_access.get(user_id, created.id_)
        
        # But it should be retrievable if we include deleted resources
        results = tags_data_access.search(user_id, include_deleted=True)
        deleted_tags = [t for t in results if t.id_ == created.id_]
        assert len(deleted_tags) == 1
        assert deleted_tags[0].is_deleted == True

    def test_search_tags(self, tags_data_access, user_id):
        """Test searching for tags."""
        # Arrange
        tag1 = TagResource(
            id=str(uuid4()),
            name="Programming",
            collection_id='b',
            created_at=datetime.now(),
            updated_at=datetime.now(),
            is_deleted=False
        )
        tag2 = TagResource(
            id=str(uuid4()),
            name="Python",
            collection_id='a',
            created_at=datetime.now(),
            updated_at=datetime.now(),
            is_deleted=False
        )
        tags_data_access.create(user_id, tag1)
        tags_data_access.create(user_id, tag2)
        
        # Act & Assert
        # Search by name
        results = tags_data_access.search(user_id, name="Program")
        assert len(results) == 1
        assert results[0].name == "Programming"
        
        results = tags_data_access.search(user_id, name="Python")
        assert len(results) == 1
        assert results[0].name == "Python"
        
        # Search by collection_id
        results = tags_data_access.search(user_id, collection_id='a')
        assert len(results) == 1
        assert results[0].name == "Python"
        
        # Search with non-matching name
        results = tags_data_access.search(user_id, name="Nonexistent")
        assert len(results) == 0
        
        # Delete a tag and verify it's not included in search results
        tags_data_access.delete(user_id, tag1.id_)
        results = tags_data_access.search(user_id, )
        assert len(results) == 1
        assert results[0].name == "Python"
        
        # But it should be included if we include deleted resources
        results = tags_data_access.search(user_id, include_deleted=True)
        assert len(results) == 2