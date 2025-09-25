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
// Request Model (Book)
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
  // ... all Book fields ...
}
```

#### GET /users/{user_id}/books
Search and filter books in user's collection.

Query Parameters:
- `title` (optional): Filter by book title
- `status` (optional): Filter by reading status (`to_read`, `reading`, `finished`)
- `tag` (optional): Filter by tag
- `author` (optional): Filter by author name
- `include_deleted` (optional): Include soft-deleted books (default: false)

Response: Array of OldBook objects

#### POST /users/{user_id}/books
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

#### GET /users/{user_id}/books/{id}
Get a specific book by ID.

#### PUT /users/{user_id}/books/{id}
Update a book.

Request Body: Same as POST /books

#### DELETE /users/{user_id}/books/{id}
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

#### GET /users/{user_id}/authors
Search authors.

Query Parameters:
- `name` (optional): Filter by author name
- `include_deleted` (optional): Include soft-deleted authors

#### POST /users/{user_id}/authors
Create an author.

#### PUT /users/{user_id}/authors/{id}
Update an author.

#### DELETE /users/{user_id}/authors/{id}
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

#### GET /users/{user_id}/tags
Search tags.

Query Parameters:
- `name` (optional): Filter by tag name
- `collection_id` (optional): Filter by collection ID
- `include_deleted` (optional): Include soft-deleted tags

#### POST /users/{user_id}/tags
Create a tag.

#### PUT /users/{user_id}/tags/{id}
Update a tag.

#### DELETE /users/{user_id}/tags/{id}
Soft-delete a tag.

### Tag Collections API

---

### Preset Tags API

Preset tags are global tags managed by admins. Any user can view and add them to their own dataset.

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
  "collection_id": "integer?",
  "is_preset": true
}
```

#### GET /preset-tags
List all preset tags (admin and user).

#### POST /preset-tags
Create a new preset tag (admin only).

#### PUT /preset-tags/{preset_id}
Update a preset tag (admin only).

#### DELETE /preset-tags/{preset_id}
Delete a preset tag (admin only).

#### POST /preset-tags/{preset_id}/add
Add a preset tag to a user's dataset (user can only add to their own dataset).

Request Body:
```json
{
  "user_id": "string",           // required
  "collection_id": "integer?"     // optional
}
```
Response: 204 No Content

---

### Preset Tag Collections API

Preset tag collections are global collections managed by admins. Any user can view and add them to their own dataset.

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
  "color": "string?",
  "is_preset": true
}
```

#### GET /preset-tag-collections
List all preset tag collections (admin and user).

#### POST /preset-tag-collections
Create a new preset tag collection (admin only).

#### PUT /preset-tag-collections/{preset_id}
Update a preset tag collection (admin only).

#### DELETE /preset-tag-collections/{preset_id}
Delete a preset tag collection (admin only).

#### POST /preset-tag-collections/{preset_id}/add
Add a preset tag collection to a user's dataset (user can only add to their own dataset).

Request Body:
```json
{
  "user_id": "string",       // required
  "color": "string?",        // optional, overrides default color
  "tag_ids": ["string"]?     // optional, list of tag IDs to include
}
```
Response: 204 No Content

---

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

#### GET /users/{user_id}/public-books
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
