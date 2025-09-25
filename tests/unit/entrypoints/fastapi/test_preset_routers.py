import pytest
from fastapi.testclient import TestClient
from app.entrypoints.fastapi.app import Librarian
from app.business_logic.managers.managers import Managers
from app.ports.metrics.publisher.metric_publisher import MetricPublisher
from contextvars import ContextVar

# Fixtures for app and dependencies
@pytest.fixture
def user_context():
    ctx = ContextVar("current_user")
    ctx.set({"id": "user1", "is_admin": True})
    return ctx

@pytest.fixture
def managers(mocker):
    # Mock all managers
    m = mocker.Mock(spec=Managers)
    m.preset_tags = mocker.Mock()
    m.preset_tag_collections = mocker.Mock()
    return m

@pytest.fixture
def app(managers, user_context):
    return Librarian(
        managers=managers,
        metric_publisher=MetricPublisher(),
        user_context=user_context,
        title="Test API",
        version="0.1.0"
    )

@pytest.fixture
def client(app):
    return TestClient(app)

# Test /preset-tags/add endpoint
class TestPresetTagsRouter:
    def test_add_preset_tag(self, client, managers):
        managers.preset_tags.add_to_user.return_value = None
        resp = client.post("/preset-tags/123/add", json={"user_id": "user1", "collection_id": 42})
        assert resp.status_code == 204
        managers.preset_tags.add_to_user.assert_called_once_with(
            "123", "user1", collection_id=42, user_auth=pytest.ANY
        )

# Test /preset-tag-collections/add endpoint
class TestPresetTagCollectionsRouter:
    def test_add_preset_tag_collection(self, client, managers):
        managers.preset_tag_collections.add_to_user.return_value = None
        resp = client.post(
            "/preset-tag-collections/456/add",
            json={"user_id": "user1", "color": "#ff0000", "tag_ids": ["t1", "t2"]}
        )
        assert resp.status_code == 204
        managers.preset_tag_collections.add_to_user.assert_called_once_with(
            "456", "user1", color="#ff0000", tag_ids=["t1", "t2"], user_auth=pytest.ANY
        )
