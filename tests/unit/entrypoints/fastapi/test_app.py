from contextvars import ContextVar
from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from app.business_logic.managers.managers import Managers
from app.business_logic.managers.public_book_manager import PublicBookManager
from app.entrypoints.fastapi.app import Librarian
from app.models.metric import MetricType
from app.models.public_book import PublicBookResource
from tests.conftest import user_id
from tests.unit.book_providers import MockPublicBookProvider
from tests.unit.business_logic.managers.mocks import (
    MockAuthorManager,
    MockBookManager,
    MockTagsManager,
    MockTagCollectionManager,
    MockUserManager,
)
from tests.unit.metrics.publisher import MockMetricPublisher


@pytest.fixture
def mock_public_book_provider():
    """Create a MockPublicBookProvider for testing."""
    provider = MockPublicBookProvider()

    # Add sample books
    sample_books = [
        PublicBookResource(
            id="book1",
            title="Test Book 1",
            authors=["Author 1"],
            description="Description 1",
            page_count=100,
            isbn="1234567890",
            publish_date=datetime(2020, 1, 1),
            cover_url="https://example.com/cover1.jpg",
            publisher="Publisher 1"
        ),
        PublicBookResource(
            id="book2",
            title="Test Book 2",
            authors=["Author 2"],
            description="Description 2",
            page_count=200,
            isbn="0987654321",
            publish_date=datetime(2021, 1, 1),
            cover_url="https://example.com/cover2.jpg",
            publisher="Publisher 2"
        ),
    ]

    provider.add_title_search_result("Test Book", sample_books)
    provider.add_author_search_result("Author 1", [sample_books[0]])
    provider.add_isbn_search_result("1234567890", sample_books[0])

    return provider


@pytest.fixture
def mock_managers(mock_public_book_provider):
    """Create a Managers instance with mock managers."""
    return Managers(
        authors=MockAuthorManager(),
        books=MockBookManager(),
        tags=MockTagsManager(),
        tag_collections=MockTagCollectionManager(),
        users=MockUserManager(),
        public_books=PublicBookManager(book_provider=mock_public_book_provider),
    )


@pytest.fixture
def mock_metric_publisher():
    """Create a MockMetricPublisher for testing."""
    return MockMetricPublisher()


@pytest.fixture
def app(mock_managers, mock_metric_publisher):
    """Create a FastAPI app with mock managers and metric publisher."""
    return Librarian(
        managers=mock_managers,
        metric_publisher=mock_metric_publisher,
        user_context=ContextVar('current_user'),
        title="Test Librarian API",
        version="0.1.0",
    )


@pytest.fixture
def client(app):
    """Create a TestClient for the FastAPI app."""
    return TestClient(app)


@pytest.fixture
def auth_headers(user_id):
    """Create authentication headers with a test token."""
    return {"Authorization": f"Bearer {user_id}"}


class TestApp:
    """Tests for the FastAPI app."""

    def test_app_creation(self, app):
        """Test that the app can be created with mock managers."""
        assert app is not None
        assert app.title == "Test Librarian API"
        assert app.version == "0.1.0"

    def test_metrics_recording(self, client, mock_metric_publisher):
        """Test that metrics are recorded for requests and responses."""
        # Clear any existing metrics
        mock_metric_publisher.clear()

        # Make a request
        response = client.get("/auth/token")

        # Check that metrics were published
        metrics = mock_metric_publisher.get_published_metrics()
        assert len(metrics) >= 2  # At least one for request and one for response

        # Check request metric
        request_metrics = [m for m in metrics if m.type == MetricType.REQUEST]
        assert len(request_metrics) >= 1
        assert request_metrics[0].model_extra["method"] == "GET"
        assert "/auth/token" in request_metrics[0].model_extra["url"]

        # Check response metric
        response_metrics = [m for m in metrics if m.type == MetricType.RESPONSE]
        assert len(response_metrics) >= 1
        assert response_metrics[0].model_extra["method"] == "GET"
        assert "/auth/token" in response_metrics[0].model_extra["url"]
        assert response_metrics[0].model_extra["status_code"] == response.status_code

    def test_protected_endpoint_with_auth(self, client, auth_headers, user_id):
        """Test a protected endpoint with authentication."""
        response = client.get(f"/users/{user_id}/books", headers=auth_headers)
        assert response.status_code == 200

    def test_protected_endpoint_without_auth(self, client, user_id):
        """Test a protected endpoint without authentication."""
        response = client.get(f"/users/{user_id}/books")
        assert response.status_code == 403
        assert "detail" in response.json()

    def test_books_crud(self, client, auth_headers, user_id):
        """Test CRUD operations for books."""
        # Create a book
        book_data = {
            "title": "Test Book",
            "status": "reading",
            "cover_url": "https://example.com/cover.jpg",
            "page_count": 200,
        }
        response = client.post(
            f"/users/{user_id}/books",
            json=book_data,
            headers=auth_headers,
        )
        assert response.status_code == 200
        book_id = response.json()["id"]
        assert response.json()["title"] == book_data["title"]

        # Get the book
        response = client.get(
            f"/users/{user_id}/books/{book_id}",
            headers=auth_headers,
        )
        assert response.status_code == 200
        assert response.json()["id"] == book_id
        assert response.json()["title"] == book_data["title"]

        # Update the book
        updated_book_data = {
            "title": "Updated Test Book",
            "status": "finished",
            "cover_url": "https://example.com/updated-cover.jpg",
            "page_count": 300,
        }
        response = client.put(
            f"/users/{user_id}/books/{book_id}",
            json=updated_book_data,
            headers=auth_headers,
        )
        assert response.status_code == 200
        assert response.json()["id"] == book_id
        assert response.json()["title"] == updated_book_data["title"]
        assert response.json()["status"] == updated_book_data["status"]

        # Delete the book
        response = client.delete(
            f"/users/{user_id}/books/{book_id}",
            headers=auth_headers,
        )
        assert response.status_code == 200
        assert response.json()["id"] == book_id
        assert response.json()["is_deleted"] is True

    def test_nonexistent_resource(self, client, auth_headers, user_id):
        """Test getting a non-existent resource."""
        response = client.get(
            f"/users/{user_id}/books/nonexistent-id",
            headers=auth_headers,
        )
        assert response.status_code == 404
        assert "detail" in response.json()
        assert "Resource not found" in response.json()["detail"]

    def test_validation_error(self, client, auth_headers, user_id):
        """Test validation error for invalid input."""
        # Missing required fields
        book_data = {
            "title": "Test Book",
            # Missing status, cover_url, and page_count
        }
        response = client.post(
            f"/users/{user_id}/books",
            json=book_data,
            headers=auth_headers,
        )
        assert response.status_code == 422
        assert "detail" in response.json()

    def test_unauthorized_access(self, client, auth_headers):
        """Test unauthorized access to another user's resources."""
        # Try to access another user's resources
        response = client.get(
            "/users/nonexistent-user-id/books",
            headers=auth_headers,
        )
        assert response.status_code == 403
        assert "detail" in response.json()

    def test_search_user_books(self, client, auth_headers, user_id):
        """Test searching for user's books with various parameters."""
        # Create a book
        book_data = {
            "title": "Test Book",
            "status": "reading",
            "cover_url": "https://example.com/cover.jpg",
            "page_count": 200,
        }
        response = client.post(
            f"/users/{user_id}/books",
            json=book_data,
            headers=auth_headers,
        )
        assert response.status_code == 200

        # Search by title
        response = client.get(
            f"/users/{user_id}/books?title=Test",
            headers=auth_headers,
        )
        assert response.status_code == 200
        assert len(response.json()) > 0

        # Search by status
        response = client.get(
            f"/users/{user_id}/books?status=reading",
            headers=auth_headers,
        )
        assert response.status_code == 200
        assert len(response.json()) > 0

        # Search by tag (will return empty list since no tags are associated)
        response = client.get(
            f"/users/{user_id}/books?tag=nonexistent-tag",
            headers=auth_headers,
        )
        assert response.status_code == 200
        assert len(response.json()) == 0

        # Search by author (will return empty list since no authors are associated)
        response = client.get(
            f"/users/{user_id}/books?author=nonexistent-author",
            headers=auth_headers,
        )
        assert response.status_code == 200
        assert len(response.json()) == 0

    def test_authors_crud(self, client, auth_headers, user_id):
        """Test CRUD operations for authors."""
        # Create an author
        author_data = {
            "name": "Test Author",
        }
        response = client.post(
            f"/users/{user_id}/authors",
            json=author_data,
            headers=auth_headers,
        )
        assert response.status_code == 200
        author_id = response.json()["id"]
        assert response.json()["name"] == author_data["name"]

        # Get the author
        response = client.get(
            f"/users/{user_id}/authors/{author_id}",
            headers=auth_headers,
        )
        assert response.status_code == 200
        assert response.json()["id"] == author_id
        assert response.json()["name"] == author_data["name"]

        # Update the author
        updated_author_data = {
            "name": "Updated Test Author",
        }
        response = client.put(
            f"/users/{user_id}/authors/{author_id}",
            json=updated_author_data,
            headers=auth_headers,
        )
        assert response.status_code == 200
        assert response.json()["id"] == author_id
        assert response.json()["name"] == updated_author_data["name"]

        # Delete the author
        response = client.delete(
            f"/users/{user_id}/authors/{author_id}",
            headers=auth_headers,
        )
        assert response.status_code == 200
        assert response.json()["id"] == author_id
        assert response.json()["is_deleted"] is True

    def test_tags_crud(self, client, auth_headers, user_id):
        """Test CRUD operations for tags."""
        # Create a tag
        tag_data = {
            "name": "Test Tag",
            "collection_id": 'abcd1234-5678-90ab-cdef-1234567890ab',
        }
        response = client.post(
            f"/users/{user_id}/tags",
            json=tag_data,
            headers=auth_headers,
        )
        assert response.status_code == 200
        tag_id = response.json()["id"]
        assert response.json()["name"] == tag_data["name"]

        # Get the tag
        response = client.get(
            f"/users/{user_id}/tags/{tag_id}",
            headers=auth_headers,
        )
        assert response.status_code == 200
        assert response.json()["id"] == tag_id
        assert response.json()["name"] == tag_data["name"]

        # Update the tag
        updated_tag_data = {
            "name": "Updated Test Tag",
            "collection_id": 'xyz9876-5432-10ab-cdef-0987654321ba',
        }
        response = client.put(
            f"/users/{user_id}/tags/{tag_id}",
            json=updated_tag_data,
            headers=auth_headers,
        )
        assert response.status_code == 200
        assert response.json()["id"] == tag_id
        assert response.json()["name"] == updated_tag_data["name"]
        assert response.json()["collection_id"] == updated_tag_data["collection_id"]

        # Delete the tag
        response = client.delete(
            f"/users/{user_id}/tags/{tag_id}",
            headers=auth_headers,
        )
        assert response.status_code == 200
        assert response.json()["id"] == tag_id
        assert response.json()["is_deleted"] is True

    def test_tag_collections_crud(self, client, auth_headers, user_id):
        """Test CRUD operations for tag collections."""
        # Create a tag collection
        collection_data = {
            "name": "Test Collection",
            "color": "#FF5733",
        }
        response = client.post(
            f"/users/{user_id}/tag-collections",
            json=collection_data,
            headers=auth_headers,
        )
        assert response.status_code == 200
        collection_id = response.json()["id"]
        assert response.json()["name"] == collection_data["name"]
        assert response.json()["color"] == collection_data["color"]

        # Get the tag collection
        response = client.get(
            f"/users/{user_id}/tag-collections/{collection_id}",
            headers=auth_headers,
        )
        assert response.status_code == 200
        assert response.json()["id"] == collection_id
        assert response.json()["name"] == collection_data["name"]
        assert response.json()["color"] == collection_data["color"]

        # Update the tag collection
        updated_collection_data = {
            "name": "Updated Test Collection",
            "color": "#33FF57",
        }
        response = client.put(
            f"/users/{user_id}/tag-collections/{collection_id}",
            json=updated_collection_data,
            headers=auth_headers,
        )
        assert response.status_code == 200
        assert response.json()["id"] == collection_id
        assert response.json()["name"] == updated_collection_data["name"]
        assert response.json()["color"] == updated_collection_data["color"]

        # Delete the tag collection
        response = client.delete(
            f"/users/{user_id}/tag-collections/{collection_id}",
            headers=auth_headers,
        )
        assert response.status_code == 200
        assert response.json()["id"] == collection_id
        assert response.json()["is_deleted"] is True


class TestPublicBooksRouter:
    """Tests for the PublicBooksRouter."""

    def test_search_books_by_title(self, client, auth_headers):
        """Test searching for books by title."""
        response = client.get("/public_books?title=Test%20Book", headers=auth_headers)
        assert response.status_code == 200

        books = response.json()
        assert len(books) == 2
        assert books[0]["id"] == "book1"
        assert books[1]["id"] == "book2"

    def test_search_books_by_author(self, client, auth_headers):
        """Test searching for books by author."""
        response = client.get("/public_books?author=Author%201", headers=auth_headers)
        assert response.status_code == 200

        books = response.json()
        assert len(books) == 1
        assert books[0]["id"] == "book1"

    def test_search_books_by_isbn(self, client, auth_headers):
        """Test searching for books by ISBN."""
        response = client.get("/public_books?isbn=1234567890", headers=auth_headers)
        assert response.status_code == 200

        books = response.json()
        assert len(books) == 1
        assert books[0]["id"] == "book1"

    def test_search_books_with_no_criteria(self, client, auth_headers):
        """Test searching for books with no criteria."""
        response = client.get("/public_books", headers=auth_headers)
        assert response.status_code == 422
        assert "At least one search parameter" in response.json()["detail"]

    def test_search_books_with_isbn_and_other_criteria(self, client, auth_headers):
        """Test searching for books with ISBN and other criteria."""
        response = client.get("/public_books?isbn=1234567890&title=Test%20Book", headers=auth_headers)
        assert response.status_code == 422
        assert "ISBN cannot be used with other search parameters" in response.json()["detail"]
