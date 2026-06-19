# API Design Standards

REST API best practices for designing, building, and reviewing HTTP APIs.

---

## 1. Resource Naming

**Path Conventions:**
- Nouns, never verbs
- Pluralized resource names
- kebab-case for multi-word resources
- Version in base URL

| ❌ BAD | ✅ GOOD |
|--------|---------|
| `/getUsers` | `/api/v1/users` |
| `/user` | `/api/v1/users` |
| `/postsById` | `/api/v1/posts/:id` |
| `/api/users-v1` | `/api/v1/users` |
| `/api/v1/order_items` | `/api/v1/order-items` |

**JSON Field Naming:** Always camelCase

```json
{
  "userId": 123,
  "userName": "john.doe",
  "emailAddress": "john@example.com",
  "createdAt": "2026-04-22T10:30:00Z"
}
```

---

## 2. HTTP Methods

| Method | Purpose | Example | Idempotent |
|--------|---------|---------|------------|
| `GET` | Retrieve resource(s) | `GET /api/v1/users/:id` | ✅ Yes |
| `POST` | Create new resource | `POST /api/v1/users` | ❌ No |
| `PUT` | Replace resource entirely | `PUT /api/v1/users/:id` | ✅ Yes |
| `PATCH` | Partially update resource | `PATCH /api/v1/users/:id` | ❌ No |
| `DELETE` | Remove resource | `DELETE /api/v1/users/:id` | ✅ Yes |

**Rules:**
- GET must never modify state — safe and idempotent
- PUT must be idempotent
- DELETE must be idempotent — deleting non-existent returns `404`, not `500`
- POST is not idempotent

**Patterns:**
```http
# Collection
GET    /api/v1/products          # List all
POST   /api/v1/products          # Create

# Single resource
GET    /api/v1/products/:id      # Get
PUT    /api/v1/products/:id      # Replace entire
PATCH  /api/v1/products/:id      # Update specific fields
DELETE /api/v1/products/:id      # Delete

# Nested resources
GET    /api/v1/orders/:id/items  # List order items
POST   /api/v1/orders/:id/items  # Add item
```

---

## 3. HTTP Status Codes

**Success:**
| Code | Meaning | When |
|------|---------|------|
| `200 OK` | Success | Successful GET, PUT, PATCH |
| `201 Created` | Resource created | Successful POST |
| `204 No Content` | Success, no body | Successful DELETE, PUT with no response |

**Client Error:**
| Code | Meaning | When |
|------|---------|------|
| `400 Bad Request` | Invalid request | Malformed request body/parameters |
| `401 Unauthorized` | Not authenticated | Missing/invalid auth token |
| `403 Forbidden` | Not authorized | Authenticated but lacks permission |
| `404 Not Found` | Resource missing | Resource does not exist |
| `409 Conflict` | State conflict | Duplicate resource, version mismatch |
| `422 Unprocessable Entity` | Validation failed | Valid request but business rules violated |
| `429 Too Many Requests` | Rate limited | Too many requests in time window |

**Server Error:**
| Code | Meaning | When |
|------|---------|------|
| `500 Internal Server Error` | Unexpected error | Unhandled server-side failure |
| `503 Service Unavailable` | Temporarily down | Maintenance mode, overloaded |

---

## 4. Response Structure

**Success:**
```json
{
  "data": {
    "id": 123,
    "userName": "jane.doe",
    "email": "jane@example.com"
  }
}
```

**Collection with Pagination:**
```json
{
  "data": [
    { "id": 1, "name": "Product 1" },
    { "id": 2, "name": "Product 2" }
  ],
  "pagination": {
    "page": 1,
    "pageSize": 20,
    "totalItems": 150,
    "totalPages": 8,
    "hasNext": true,
    "hasPrevious": false
  }
}
```

**Error:**
```json
{
  "status": 422,
  "error": "Unprocessable Entity",
  "message": "Validation failed.",
  "errors": [
    { "field": "email", "message": "Must be a valid email address." },
    { "field": "age", "message": "Must be 18 or older." }
  ],
  "path": "/api/v1/users",
  "timestamp": "2026-04-22T10:30:00Z"
}
```

**Rules:**
- Success: Wrap in `{ "data": ... }`
- Collections: Include `pagination` metadata
- `204 No Content`: Empty body
- Error: Always include `status`, `error`, `message`, `path`, `timestamp`
- Error: Use `errors[]` for validation failures
- Never expose stack traces or internal details
- User-friendly error messages

---

## 5. Pagination

**Query Parameters:**
```http
GET /api/v1/products?page=1&pageSize=20&sort=price:desc
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `page` | number | 1 | Page number (1-indexed) |
| `pageSize` | number | 20 | Items per page |
| `sort` | string | - | Sort field and direction (e.g., `price:desc`) |

**Metadata:**
```json
{
  "pagination": {
    "page": 2,
    "pageSize": 20,
    "totalItems": 150,
    "totalPages": 8,
    "hasNext": true,
    "hasPrevious": true
  }
}
```

---

## 6. Filtering and Searching

**Filtering:**
```http
GET /api/v1/products?category=electronics&minPrice=100&maxPrice=500
GET /api/v1/users?status=active&role=admin
```

**Search:**
```http
GET /api/v1/products/search?q=laptop&category=electronics
```

---

## 7. Versioning

**URL Versioning (Recommended):**
```http
GET /api/v1/users
GET /api/v2/users
```

**Rules:**
- Version in URL path: `/api/v1/`
- Major version only (no `/api/v1.2/`)
- Increment version for breaking changes only

**Header Versioning (Alternative):**
```http
GET /api/users
Accept: application/vnd.company.api+json;version=1
```

---

## 8. Authentication and Security

**Authentication:**
```http
GET /api/v1/users
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Security Rules:**
- Always use HTTPS in production
- Never include credentials in URLs
- Use `Authorization` header for tokens
- Return `401` for missing/invalid auth
- Return `403` for insufficient permissions
- Never expose sensitive data in error messages

---

## 9. Caching

**Cache-Control:**
```http
# Cacheable
HTTP/1.1 200 OK
Cache-Control: public, max-age=3600
ETag: "abc123"

# No cache
HTTP/1.1 200 OK
Cache-Control: no-store, no-cache, must-revalidate
```

**Conditional Requests:**
```http
# Client
GET /api/v1/products/123
If-None-Match: "abc123"

# Server
HTTP/1.1 304 Not Modified
```

---

## 10. Rate Limiting

**Headers:**
```http
HTTP/1.1 200 OK
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 998
X-RateLimit-Reset: 1640000000
```

**Exceeded:**
```http
HTTP/1.1 429 Too Many Requests
Retry-After: 3600

{
  "status": 429,
  "error": "Too Many Requests",
  "message": "Rate limit exceeded. Try again in 1 hour.",
  "path": "/api/v1/users",
  "timestamp": "2026-04-22T10:30:00Z"
}
```

---

## 11. CORS

```http
Access-Control-Allow-Origin: https://example.com
Access-Control-Allow-Methods: GET, POST, PUT, PATCH, DELETE
Access-Control-Allow-Headers: Content-Type, Authorization
Access-Control-Max-Age: 86400
```

---

## 12. Best Practices Checklist

**Endpoint Design:**
- ✅ Nouns, not verbs in paths
- ✅ Plural resource names
- ✅ camelCase for JSON fields
- ✅ Version in URL (`/api/v1/`)
- ✅ Correct HTTP methods
- ✅ Correct status codes

**Response Format:**
- ✅ Wrap success in `{ "data": ... }`
- ✅ Include pagination for collections
- ✅ Consistent error structure
- ✅ User-friendly error messages
- ✅ Never expose stack traces

**Security:**
- ✅ HTTPS only in production
- ✅ `Authorization` header for auth
- ✅ Proper 401/403 usage
- ✅ No sensitive data in errors

**Performance:**
- ✅ Implement caching (ETag, Cache-Control)
- ✅ Pagination on collections
- ✅ Rate limiting
- ✅ Compression (gzip)

**Documentation:**
- ✅ OpenAPI/Swagger specification
- ✅ Example requests and responses
- ✅ Error code catalog
- ✅ Authentication guide
