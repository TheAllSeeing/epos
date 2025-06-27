# Testing in Librarian

This directory contains tests for the Librarian application.

## Test Structure

The tests are organized as follows:

- `tests/unit/`: Unit tests for individual components
  - `tests/unit/data_access/`: Tests for data access implementations
    - `tests/unit/data_access/sql/`: Tests for SQL data access implementations
  - `tests/unit/business_logic/`: Tests for business logic components
    - `tests/unit/business_logic/managers/`: Tests for business logic managers

## Testing Approach

### Data Access Testing

For testing data access implementations, we use an in-memory SQLite database. This allows us to test the SQL implementations without relying on a real database. The in-memory database is created for each test and destroyed after the test completes, ensuring test isolation.

Example:

```python
def test_create_author(authors_data_access, author_resource, user_id):
    # Act
    created = authors_data_access.create(user_id, author_resource)
    
    # Assert
    assert created.id_ == author_resource.id_
    assert created.name == author_resource.name
```

### Business Logic Testing

For testing business logic managers, we use mock implementations of the data access ports. This allows us to test the business logic without relying on a real database or data access implementation.

Example:

```python
def test_create_author(author_manager, author, user_id):
    # Act
    created = author_manager.create(user_id, author)
    
    # Assert
    assert created.name == author.name
    assert created.is_deleted == False
```

## Running Tests

To run the tests, use pytest:

```bash
# Run all tests
pytest

# Run specific tests
pytest tests/unit/data_access/sql/test_authors.py
pytest tests/unit/business_logic/managers/test_author_manager.py

# Run tests with coverage
pytest --cov=app
```

## Adding New Tests

When adding new tests, follow these guidelines:

1. Place tests in the appropriate directory based on what they're testing.
2. Use fixtures to set up test dependencies.
3. Use descriptive test names that indicate what's being tested.
4. Follow the Arrange-Act-Assert pattern in test methods.
5. Test both happy paths and edge cases.