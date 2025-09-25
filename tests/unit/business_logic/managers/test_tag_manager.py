from datetime import datetime
from unittest.mock import patch
from uuid import uuid4

import pytest

from app.business_logic.exceptions import ResourceNotFoundException
from app.business_logic.managers.tag_manager import TagsManager
from app.models.tag import Tag
from tests.unit.data_access.mocks import MockTagsDataAccess


@pytest.fixture
def mock_tags_data_access():
    """Create a mock tags data access."""
    return MockTagsDataAccess()


@pytest.fixture
def tag_manager(mock_tags_data_access):
    """Create a tag manager with a mock data access."""
    return TagsManager(mock_tags_data_access)


@pytest.fixture
def tag():
    """Create a test tag."""
    return Tag(
        name="Test Tag",
        collection_id='b'
    )


class TestTagManager:
    """Tests for TagManager."""

    def test_create_tag(self, tag_manager, tag, user_id, user_auth):
        """Test creating a tag."""
        # Act
        with patch('uuid.uuid4', return_value=uuid4()):
            created = tag_manager.create(user_id, tag, user_auth=user_auth)

        # Assert
        assert created.name == tag.name
        assert created.collection_id == tag.collection_id
        assert created.is_deleted == False
        assert isinstance(created.id_, str)
        assert isinstance(created.created_at, datetime)
        assert isinstance(created.updated_at, datetime)

    def test_get_tag(self, tag_manager, tag, user_id, user_auth):
        """Test getting a tag."""
        # Arrange
        created = tag_manager.create(user_id, tag, user_auth=user_auth)

        # Act
        retrieved = tag_manager.get(user_id, created.id_, user_auth=user_auth)

        # Assert
        assert retrieved.id_ == created.id_
        assert retrieved.name == created.name
        assert retrieved.collection_id == created.collection_id

    def test_get_nonexistent_tag(self, tag_manager, user_id, user_auth):
        """Test getting a non-existent tag."""
        # Act & Assert
        with pytest.raises(ResourceNotFoundException):
            tag_manager.get(user_id, "nonexistent-id", user_auth=user_auth)

    def test_update_tag(self, tag_manager, tag, user_id, user_auth):
        """Test updating a tag."""
        # Arrange
        created = tag_manager.create(user_id, tag, user_auth=user_auth)
        updated_tag = Tag(
            name="Updated Tag Name",
            collection_id='a'
        )

        # Act
        updated = tag_manager.update(user_id, created.id_, updated_tag, user_auth=user_auth)

        # Assert
        assert updated.id_ == created.id_
        assert updated.name == "Updated Tag Name"
        assert updated.collection_id == 'a'
        assert updated.created_at == created.created_at
        assert updated.updated_at > created.updated_at

    def test_delete_tag(self, tag_manager, tag, user_id, user_auth):
        """Test deleting a tag."""
        # Arrange
        created = tag_manager.create(user_id, tag, user_auth=user_auth)

        # Act
        deleted = tag_manager.delete(user_id, created.id_, user_auth=user_auth)

        # Assert
        assert deleted.id_ == created.id_
        assert deleted.is_deleted == True

    def test_search_tags(self, tag_manager, user_id, user_auth):
        """Test searching for tags."""
        # Arrange
        tag1 = Tag(
            name="Programming",
            collection_id='b'
        )
        tag2 = Tag(
            name="Python",
            collection_id='a'
        )
        tag_manager.create(user_id, tag1, user_auth=user_auth)
        tag_manager.create(user_id, tag2, user_auth=user_auth)

        # Act & Assert
        # Search by name
        results = tag_manager.search(user_id, name="Program", user_auth=user_auth)
        assert len(results) == 1
        assert results[0].name == "Programming"

        results = tag_manager.search(user_id, name="Python", user_auth=user_auth)
        assert len(results) == 1
        assert results[0].name == "Python"

        # Search by collection_id
        results = tag_manager.search(user_id, collection_id='a', user_auth=user_auth)
        assert len(results) == 1
        assert results[0].name == "Python"

        # Search with non-matching name
        results = tag_manager.search(user_id, name="Nonexistent", user_auth=user_auth)
        assert len(results) == 0

        # Search all tags
        results = tag_manager.search(user_id, user_auth=user_auth)
        assert len(results) == 2
