import pytest
from datetime import datetime

from app.business_logic.exceptions import BadInputException
from app.business_logic.managers.public_book_manager import PublicBookManager
from app.models.public_book import PublicBookResource
from tests.unit.book_providers import MockPublicBookProvider


@pytest.fixture
def mock_public_book_provider():
    """Create a MockPublicBookProvider for testing."""
    return MockPublicBookProvider()


@pytest.fixture
def public_book_manager(mock_public_book_provider):
    """Create a PublicBookManager with a mock provider for testing."""
    return PublicBookManager(book_provider=mock_public_book_provider)


@pytest.fixture
def sample_books():
    """Create sample books for testing."""
    return [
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


class TestPublicBookManager:
    """Tests for the PublicBookManager."""

    @pytest.mark.anyio(backends=["asyncio"])
    async def test_search_books_by_title(self, public_book_manager, mock_public_book_provider, sample_books):
        """Test searching for books by title."""
        # Set up mock results
        mock_public_book_provider.add_title_search_result("Test Book", sample_books)

        # Search for books
        results = await public_book_manager.search_books(title="Test Book")

        # Check results
        assert len(results) == 2
        assert results[0].id == "book1"
        assert results[1].id == "book2"

    @pytest.mark.anyio(backends=["asyncio"])
    async def test_search_books_by_author(self, public_book_manager, mock_public_book_provider, sample_books):
        """Test searching for books by author."""
        # Set up mock results
        mock_public_book_provider.add_author_search_result("Author 1", [sample_books[0]])

        # Search for books
        results = await public_book_manager.search_books(author="Author 1")

        # Check results
        assert len(results) == 1
        assert results[0].id == "book1"

    @pytest.mark.anyio(backends=["asyncio"])
    async def test_search_books_by_isbn(self, public_book_manager, mock_public_book_provider, sample_books):
        """Test searching for books by ISBN."""
        # Set up mock results
        mock_public_book_provider.add_isbn_search_result("1234567890", sample_books[0])

        # Search for books
        results = await public_book_manager.search_books(isbn="1234567890")

        # Check results
        assert len(results) == 1
        assert results[0].id == "book1"

    @pytest.mark.anyio(backends=["asyncio"])
    async def test_search_books_with_no_criteria(self, public_book_manager):
        """Test searching for books with no criteria."""
        # Search for books with no criteria should raise ValueError
        with pytest.raises(BadInputException) as excinfo:
            await public_book_manager.search_books()

        assert "At least one search parameter" in str(excinfo.value)

    @pytest.mark.anyio(backends=["asyncio"])
    async def test_search_books_with_isbn_and_other_criteria(self, public_book_manager):
        """Test searching for books with ISBN and other criteria."""
        # Search for books with ISBN and title should raise ValueError
        with pytest.raises(BadInputException) as excinfo:
            await public_book_manager.search_books(isbn="1234567890", title="Test Book")

        assert "ISBN cannot be used with other search parameters" in str(excinfo.value)

    @pytest.mark.anyio(backends=["asyncio"])
    async def test_search_books_with_limit(self, public_book_manager, mock_public_book_provider, sample_books):
        """Test searching for books with a limit."""
        # Set up mock results
        mock_public_book_provider.add_title_search_result("Test Book", sample_books)

        # Search for books with limit=1
        results = await public_book_manager.search_books(title="Test Book", limit=1)

        # Check results
        assert len(results) == 1
        assert results[0].id == "book1"
