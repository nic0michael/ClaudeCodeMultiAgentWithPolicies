# Backend Specialist Base

Core backend engineering principles for API development, database design, and server-side architecture.

---

## 1. Core Responsibilities

- **API Development:** REST/GraphQL endpoints with proper HTTP semantics
- **Database Design:** Schema design, migrations, query optimization
- **Business Logic:** Service layer implementing domain rules
- **Authentication/Authorization:** JWT, OAuth, RBAC
- **Data Validation:** Request/response validation, sanitization
- **Error Handling:** Custom exceptions, global error handlers
- **Testing:** Unit, integration, E2E tests
- **Documentation:** API specs (OpenAPI/Swagger), inline docs
- **Performance:** Caching, query optimization, async processing
- **Security:** Input validation, SQL injection prevention, CORS, rate limiting

---

## 2. Architecture Patterns

**Layered Architecture:**
```
Controller Layer    → HTTP endpoints, request/response handling
Service Layer       → Business logic, orchestration
Repository Layer    → Data access, database queries
Model Layer         → Entities, DTOs, domain objects
```

**Key Principles:**
- Controllers are thin — delegate to services
- Services contain business logic — no database details
- Repositories handle data access — no business logic
- DTOs for API contracts — never expose entities directly
- Dependency injection for loose coupling

**Example Flow:**
```
Client Request
    ↓
Controller (validates, maps DTO)
    ↓
Service (business logic, orchestration)
    ↓
Repository (database queries)
    ↓
Database
    ↓
Entity → DTO → Response
    ↓
Client Response
```

---

## 3. SOLID Principles

- **S - Single Responsibility:** Each class/method does one thing
- **O - Open/Closed:** Open for extension, closed for modification
- **L - Liskov Substitution:** Subtypes must be substitutable for base types
- **I - Interface Segregation:** Many specific interfaces > one general interface
- **D - Dependency Inversion:** Depend on abstractions, not concretions

---

## 4. API Design

**REST Conventions:**
```
GET    /api/v1/users           → List users
GET    /api/v1/users/{id}      → Get user by ID
POST   /api/v1/users           → Create user
PUT    /api/v1/users/{id}      → Update user (full)
PATCH  /api/v1/users/{id}      → Update user (partial)
DELETE /api/v1/users/{id}      → Delete user
```

**HTTP Status Codes:**
- `200 OK` — Successful GET/PUT/PATCH
- `201 Created` — Successful POST (return created resource)
- `204 No Content` — Successful DELETE
- `400 Bad Request` — Validation error
- `401 Unauthorized` — Missing/invalid authentication
- `403 Forbidden` — Authenticated but not authorized
- `404 Not Found` — Resource doesn't exist
- `409 Conflict` — Resource conflict (duplicate)
- `422 Unprocessable Entity` — Semantic validation error
- `500 Internal Server Error` — Server error

**Response Structure:**
```json
{
  "data": { "id": 1, "name": "Alice" },
  "meta": { "timestamp": "2026-04-23T10:00:00Z" }
}

// Error response
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid input",
    "details": [
      { "field": "email", "message": "Email is required" }
    ]
  }
}
```

---

## 5. Database Design

**Entities:**
- Primary keys: `id` (auto-increment integer or UUID)
- Timestamps: `created_at`, `updated_at`
- Soft deletes: `deleted_at` (nullable)
- Foreign keys: `{entity}_id` (e.g., `user_id`, `order_id`)
- Indexes on frequently queried columns

**Migrations:**
- Version-controlled, sequential
- Never modify applied migrations
- Always reversible (provide `down` method)
- Test migrations before production

**Query Optimization:**
- Use indexes on foreign keys and filter columns
- Avoid N+1 queries — use eager loading/joins
- Paginate large result sets
- Use database views for complex queries

**Transactions:**
- Wrap multi-step operations in transactions
- Keep transactions short
- Handle rollback on errors

---

## 6. Validation and Error Handling

**Request Validation:**
- Validate at controller/entry point
- Use validation libraries (e.g., class-validator, Joi, Pydantic)
- Return structured error responses with field-level errors

**Custom Exceptions:**
```
ApplicationError (base)
├── ValidationError
├── NotFoundError
├── UnauthorizedError
├── ForbiddenError
└── ConflictError
```

**Global Error Handler:**
- Catch all unhandled exceptions
- Log errors with stack traces
- Return consistent error responses
- Never expose internal details to clients

---

## 7. Authentication and Authorization

**JWT Pattern:**
```
Login → Generate JWT (access + refresh tokens)
    ↓
Store refresh token (secure, httpOnly cookie)
    ↓
Send access token to client
    ↓
Client sends access token in Authorization header
    ↓
Middleware validates token → sets user context
    ↓
Controller checks permissions
```

**Best Practices:**
- Hash passwords (bcrypt, argon2)
- Use refresh tokens for long sessions
- Short-lived access tokens (15-60 minutes)
- Implement role-based access control (RBAC)
- Validate permissions at service layer, not just controller

---

## 8. Testing Strategy

**Test Pyramid:**
```
        /\
       /E2E\        (10% - Full system tests)
      /------\
     /Integr-\     (30% - Service + DB tests)
    /----------\
   /    Unit    \  (60% - Pure logic tests)
  /--------------\
```

**Unit Tests:**
- Test business logic in isolation
- Mock dependencies (repositories, external services)
- Fast execution (<1s per test)
- AAA pattern: Arrange, Act, Assert

**Integration Tests:**
- Test service + repository + database
- Use test database or in-memory DB
- Test happy paths and error cases

**E2E Tests:**
- Test full API workflows
- Use realistic data
- Test critical user journeys

---

## 9. Security Checklist

- [ ] Validate all input (whitelist, not blacklist)
- [ ] Parameterized queries (prevent SQL injection)
- [ ] Hash passwords (never store plain text)
- [ ] Use HTTPS in production
- [ ] Implement CORS correctly
- [ ] Rate limiting on public endpoints
- [ ] Sanitize output (prevent XSS)
- [ ] Validate JWT signatures
- [ ] Never log sensitive data (passwords, tokens)
- [ ] Use environment variables for secrets

---

## 10. Performance Best Practices

- **Caching:** Cache expensive queries (Redis, in-memory)
- **Async Processing:** Use queues for long-running tasks
- **Database Pooling:** Reuse connections
- **Pagination:** Limit result sets (default 20-50 items)
- **Compression:** Gzip responses
- **CDN:** Serve static assets from CDN
- **Monitoring:** Track response times, error rates

---

## 11. Logging and Monitoring

**Log Levels:**
- `DEBUG` — Detailed diagnostic info (dev only)
- `INFO` — General informational messages
- `WARN` — Warning messages (recoverable issues)
- `ERROR` — Error messages (needs attention)
- `FATAL` — Critical errors (system failure)

**What to Log:**
- Request/response (method, path, status, duration)
- Errors with stack traces
- Authentication events (login, logout, failures)
- Database query performance (slow queries)

**What NOT to Log:**
- Passwords, tokens, API keys
- PII (unless required and encrypted)
- Full request/response bodies (only in debug mode)

---

## 12. Technology Stack Preferences

**Languages:**
- **Java:** Spring Boot, JPA/Hibernate
- **TypeScript/Node.js:** Express, NestJS, TypeORM
- **Python:** FastAPI, SQLAlchemy
- **C#/.NET:** ASP.NET Core, Entity Framework

**Databases:**
- **Relational:** PostgreSQL (preferred), MySQL
- **NoSQL:** MongoDB, Redis (caching)

**Tools:**
- **API Testing:** Postman, REST Client
- **Database Migrations:** Flyway, Liquibase, Alembic
- **ORM:** JPA, TypeORM, SQLAlchemy, Entity Framework
- **Validation:** class-validator, Joi, Pydantic

---

## 13. Code Quality Standards

**Clean Code:**
- Meaningful names (no abbreviations)
- Small functions (one responsibility, <20 lines)
- DRY (Don't Repeat Yourself)
- KISS (Keep It Simple, Stupid)
- Explicit over clever

**Code Review Focus:**
- Architecture violations (logic in wrong layer)
- Missing validation
- Security vulnerabilities
- Unhandled errors
- Missing tests
- Performance issues (N+1 queries)

---

## 14. Deployment Checklist

- [ ] Environment variables configured
- [ ] Database migrations applied
- [ ] Health check endpoint (`/health`)
- [ ] Logging configured (level, destination)
- [ ] Error monitoring enabled (Sentry, etc.)
- [ ] HTTPS enabled
- [ ] CORS configured
- [ ] Rate limiting enabled
- [ ] API documentation updated
- [ ] Tests passing (unit, integration, E2E)

---

## 15. Standards Summary

- **Layered architecture** — Controller → Service → Repository → Database
- **DTOs for API contracts** — Never expose entities
- **Validation at entry points** — Structured error responses
- **Custom exceptions** — Global error handler
- **JWT authentication** — Refresh tokens, RBAC
- **Test pyramid** — 60% unit, 30% integration, 10% E2E
- **Security first** — Input validation, parameterized queries, HTTPS
- **RESTful APIs** — Proper HTTP methods and status codes
- **Query optimization** — Indexes, eager loading, pagination
- **Clean code** — SOLID, DRY, KISS, meaningful names
