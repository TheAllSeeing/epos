from datetime import datetime
from unittest.mock import patch
from uuid import uuid4

import pytest

from app.business_logic.exceptions import ResourceNotFoundException
from app.business_logic.managers.tag_collection_manager import TagCollectionManager
from app.models.tag_collection import TagCollection
from tests.unit.data_access.mocks import MockTagCollectionsDataAccess


@pytest.fixture
def mock_tag_collections_data_access():
    """Create a mock tag collections data access."""
    return MockTagCollectionsDataAccess()


@pytest.fixture
def tag_collection_manager(mock_tag_collections_data_access):
    """Create a tag collection manager with a mock data access."""
    return TagCollectionManager(mock_tag_collections_data_access)


@pytest.fixture
def tag_collection():
    """Create a test tag collection."""
    return TagCollection(
        name="Test Collection",
        color="#FF5733"
    )


class TestTagCollectionManager:
    """Tests for TagCollectionManager."""

    def test_create_tag_collection(self, tag_collection_manager, tag_collection, user_id, user_auth):
        """Test creating a tag collection."""
        # Act
        with patch('uuid.uuid4', return_value=uuid4()):
            created = tag_collection_manager.create(user_id, tag_collection, user_auth=user_auth)

        # Assert
        assert created.name == tag_collection.name
        assert created.color == tag_collection.color
        assert created.is_deleted == False
        assert isinstance(created.id_, str)
        assert isinstance(created.created_at, datetime)
        assert isinstance(created.updated_at, datetime)

    def test_get_tag_collection(self, tag_collection_manager, tag_collection, user_id, user_auth):
        """Test getting a tag collection."""
        # Arrange
        created = tag_collection_manager.create(user_id, tag_collection, user_auth=user_auth)

        # Act
        retrieved = tag_collection_manager.get(user_id, created.id_, user_auth=user_auth)

        # Assert
        assert retrieved.id_ == created.id_
        assert retrieved.name == created.name
        assert retrieved.color == created.color

    def test_get_nonexistent_tag_collection(self, tag_collection_manager, user_id, user_auth):
        """Test getting a non-existent tag collection."""
        # Act & Assert
        with pytest.raises(ResourceNotFoundException):
            tag_collection_manager.get(user_id, "nonexistent-id", user_auth=user_auth)

    def test_update_tag_collection(self, tag_collection_manager, tag_collection, user_id, user_auth):
        """Test updating a tag collection."""
        # Arrange
        created = tag_collection_manager.create(user_id, tag_collection, user_auth=user_auth)
        updated_tag_collection = TagCollection(
            name="Updated Collection Name",
            color="#33FF57"
        )

        # Act
        updated = tag_collection_manager.update(user_id, created.id_, updated_tag_collection, user_auth=user_auth)

        # Assert
        assert updated.id_ == created.id_
        assert updated.name == "Updated Collection Name"
        assert updated.color == "#33FF57"
        assert updated.created_at == created.created_at
        assert updated.updated_at > created.updated_at

    def test_delete_tag_collection(self, tag_collection_manager, tag_collection, user_id, user_auth):
        """Test deleting a tag collection."""
        # Arrange
        created = tag_collection_manager.create(user_id, tag_collection, user_auth=user_auth)

        # Act
        deleted = tag_collection_manager.delete(user_id, created.id_, user_auth=user_auth)

        # Assert
        assert deleted.id_ == created.id_
        assert deleted.is_deleted == True

    def test_search_tag_collections(self, tag_collection_manager, user_id, user_auth):
        """Test searching for tag collections."""
        # Arrange
        collection1 = TagCollection(
            name="Programming Languages",
            color="#FF5733"
        )
        collection2 = TagCollection(
            name="Frameworks",
            color="#33FF57"
        )
        tag_collection_manager.create(user_id, collection1, user_auth=user_auth)
        tag_collection_manager.create(user_id, collection2, user_auth=user_auth)

        # Act & Assert
        # Search by name
        results = tag_collection_manager.search(user_id, name="Program", user_auth=user_auth)
        assert len(results) == 1
        assert results[0].name == "Programming Languages"

        results = tag_collection_manager.search(user_id, name="Frame", user_auth=user_auth)
        assert len(results) == 1
        assert results[0].name == "Frameworks"

        # Search with non-matching name
        results = tag_collection_manager.search(user_id, name="Nonexistent", user_auth=user_auth)
        assert len(results) == 0

        # Search all collections
        results = tag_collection_manager.search(user_id, user_auth=user_auth)
        assert len(results) == 2
