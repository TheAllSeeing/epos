# Librarian API

A REST API for managing personal book collections, authors, tags, and reading progress.

## Authentication

The API uses Stack Auth for authentication. All endpoints (except public books) require an API key header.

### Authentication Header
```
Authorization: Bearer your-access-token
```

To obtain an access token:
1. Make a direct request to Stack Auth service with your credentials
2. Use the provided token in all subsequent requests to this API

Authentication errors:
- 401 Unauthorized - Invalid or missing access token
- 403 Forbidden - User doesn't have permission for the requested resource

## API Specification

### Books API

Models:
```json
// Request Model (OldBook)
{
  "title": "string",
  "cover_url": "string (URL)",
  "status": "to_read|reading|finished",
  "authors": ["string"],
  "description": "string",
  "page_count": "integer",
  "current_page": "integer",
  "isbn": "integer?",
  "publish_date": "datetime?",
  "edition_date": "datetime?",
  "tags": ["string"],
  "backmatter_roman": "boolean",
  "rereading_page": "integer?"
}

// Response Model (BookResource) includes additional fields:
{
  "id": "string",
  "created_at": "datetime",
  "updated_at": "datetime",
  "deleted_at": "datetime?",
  // ... all OldBook fields ...
}
```

#### GET /books
Search and filter books in user's collection.

Query Parameters:
- `title` (optional): Filter by book title
- `status` (optional): Filter by reading status (`to_read`, `reading`, `finished`)
- `tag` (optional): Filter by tag
- `author` (optional): Filter by author name
- `include_deleted` (optional): Include soft-deleted books (default: false)

Response: Array of OldBook objects

#### POST /books
Create a new book.

Request Body:
```json
{
  "title": "string",
  "cover_url": "string (URL)",
  "status": "to_read|reading|finished",
  "authors": ["string"],
  "description": "string",
  "page_count": "integer",
  "current_page": "integer",
  "isbn": "integer?",
  "publish_date": "datetime?",
  "edition_date": "datetime?",
  "tags": ["string"],
  "backmatter_roman": "boolean",
  "rereading_page": "integer?"
}
```

Business Rules:
- Current page cannot exceed page count
- Status must be 'finished' if current_page equals page_count

#### GET /books/{id}
Get a specific book by ID.

#### PUT /books/{id}
Update a book.

Request Body: Same as POST /books

#### DELETE /books/{id}
Soft-delete a book.

#### OldBook Chapters

- GET /books/{id}/chapters - List chapters
- POST /books/{id}/chapters - Add a chapter
- DELETE /books/{id}/chapters/{chapter_id} - Remove a chapter

### Authors API

Models:
```json
// Request Model (Author)
{
  "name": "string"
}

// Response Model (AuthorResource) includes additional fields:
{
  "id": "string",
  "created_at": "datetime",
  "updated_at": "datetime",
  "deleted_at": "datetime?",
  "name": "string"
}
```

#### GET /authors
Search authors.

Query Parameters:
- `name` (optional): Filter by author name
- `include_deleted` (optional): Include soft-deleted authors

#### POST /authors
Create an author.

#### PUT /authors/{id}
Update an author.

#### DELETE /authors/{id}
Soft-delete an author.

### Tags API

Models:
```json
// Request Model (Tag)
{
  "name": "string",
  "collection_id": "integer?"
}

// Response Model (TagResource) includes additional fields:
{
  "id": "string",
  "created_at": "datetime",
  "updated_at": "datetime",
  "deleted_at": "datetime?",
  "name": "string",
  "collection_id": "integer?"
}
```

#### GET /tags
Search tags.

Query Parameters:
- `name` (optional): Filter by tag name
- `collection_id` (optional): Filter by collection ID
- `include_deleted` (optional): Include soft-deleted tags

#### POST /tags
Create a tag.

#### PUT /tags/{id}
Update a tag.

#### DELETE /tags/{id}
Soft-delete a tag.

### Tag Collections API

Models:
```json
// Request Model (TagCollection)
{
  "name": "string",
  "color": "string?"
}

// Response Model (TagCollectionResource) includes additional fields:
{
  "id": "string",
  "created_at": "datetime",
  "updated_at": "datetime",
  "deleted_at": "datetime?",
  "name": "string",
  "color": "string?"
}
```

### Public Books API

#### GET /public-books
Search for books in public catalogs.

Query Parameters:
- `title` (optional): OldBook title to search for
- `author` (optional): Author name to search for
- `isbn` (optional): ISBN to search for
- `skip` (optional): Number of results to skip
- `limit` (optional): Number of results to return

Business Rules:
- At least one of title, author, or isbn must be provided
- If isbn is provided, title and author must not be provided

## Error Responses

The API uses standard HTTP status codes and returns error responses in the following format:

```json
{
  "detail": "Error message",
  "additional_fields": "Additional error context"
}
```

Common error codes:
- 400 Bad Request - Invalid request format
- 401 Unauthorized - Authentication required
- 403 Forbidden - Insufficient permissions
- 404 Not Found - Resource not found
- 409 Conflict - Resource conflict
- 422 Unprocessable Entity - Invalid input data
- 503 Service Unavailable - External service unavailable

For 5xx errors, a transaction_id is included in the response for debugging purposes.
