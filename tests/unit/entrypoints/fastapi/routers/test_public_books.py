import pytest
from datetime import datetime
from fastapi.testclient import TestClient
from fastapi import FastAPI

from app.entrypoints.fastapi.routers.public_books import PublicBooksRouter
from app.business_logic.managers.public_book_manager import PublicBookManager
from app.models.public_book import PublicBookResource
from tests.unit.book_providers import MockPublicBookProvider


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
def public_book_manager(mock_public_book_provider):
    """Create a PublicBookManager with a mock provider for testing."""
    return PublicBookManager(book_provider=mock_public_book_provider)


@pytest.fixture
def public_books_router(public_book_manager):
    """Create a PublicBooksRouter for testing."""
    return PublicBooksRouter(manager=public_book_manager)


@pytest.fixture
def app(public_books_router):
    """Create a FastAPI app with the PublicBooksRouter for testing."""
    app = FastAPI()
    app.include_router(public_books_router, prefix="/public_books")
    return app


@pytest.fixture
def client(app):
    """Create a TestClient for the FastAPI app."""
    return TestClient(app)


class TestPublicBooksRouter:
    """Tests for the PublicBooksRouter."""

    def test_search_books_by_title(self, client):
        """Test searching for books by title."""
        response = client.get("/public_books?title=Test%20Book")
        assert response.status_code == 200
        
        books = response.json()
        assert len(books) == 2
        assert books[0]["id"] == "book1"
        assert books[1]["id"] == "book2"

    def test_search_books_by_author(self, client):
        """Test searching for books by author."""
        response = client.get("/public_books?author=Author%201")
        assert response.status_code == 200
        
        books = response.json()
        assert len(books) == 1
        assert books[0]["id"] == "book1"

    def test_search_books_by_isbn(self, client):
        """Test searching for books by ISBN."""
        response = client.get("/public_books?isbn=1234567890")
        assert response.status_code == 200
        
        books = response.json()
        assert len(books) == 1
        assert books[0]["id"] == "book1"

    def test_search_books_with_no_criteria(self, client):
        """Test searching for books with no criteria."""
        response = client.get("/public_books")
        assert response.status_code == 422
        assert "At least one search parameter" in response.json()["detail"]

    def test_search_books_with_isbn_and_other_criteria(self, client):
        """Test searching for books with ISBN and other criteria."""
        response = client.get("/public_books?isbn=1234567890&title=Test%20Book")
        assert response.status_code == 422
        assert "ISBN cannot be used with other search parameters" in response.json()["detail"]