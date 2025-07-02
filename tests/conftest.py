import pytest
from sqlalchemy.engine import Engine
from sqlmodel import SQLModel, create_engine, Session


@pytest.fixture
def in_memory_db_engine() -> Engine:
    """Create an in-memory SQLite database engine for testing."""
    engine = create_engine("sqlite:///:memory:", echo=False)
    SQLModel.metadata.create_all(engine)
    return engine


@pytest.fixture
def db_session(in_memory_db_engine: Engine):
    """Create a database session for testing."""
    with Session(in_memory_db_engine) as session:
        yield session


@pytest.fixture
def user_id() -> str:
    """Return a test user ID."""
    return "test-user-id"

@pytest.fixture
def anyio_backend():
    return "asyncio"